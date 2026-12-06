package com.quizverse.mcp;

import com.quizverse.model.McpToken;
import com.quizverse.model.User;
import com.quizverse.repository.McpTokenRepository;
import com.quizverse.repository.UserRepository;
import com.quizverse.security.AppUserDetailsService;
import com.quizverse.security.RateLimiter;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.security.Principal;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Profile page: personal access tokens that let an AI assistant use QuizVerse through the MCP server (/mcp). */
@RestController
@RequestMapping("/api/me/mcp-tokens")
public class McpTokenController {

    private final McpTokenRepository tokens;
    private final McpTokenService service;
    private final UserRepository users;
    private final AppUserDetailsService userDetails;
    private final RateLimiter limiter;

    public McpTokenController(McpTokenRepository tokens, McpTokenService service, UserRepository users,
                              AppUserDetailsService userDetails, RateLimiter limiter) {
        this.tokens = tokens;
        this.service = service;
        this.users = users;
        this.userDetails = userDetails;
        this.limiter = limiter;
    }

    /** {@code days}: how long the token works, 1-365 (default 90). */
    public record CreateRequest(@NotBlank @Size(max = 60) String name,
                                @NotEmpty @Size(max = 3) List<@Pattern(regexp = "read|write|admin") String> scopes,
                                @Min(1) @Max(365) Integer days) {}

    public record TokenView(Long id, String name, List<String> scopes, Instant createdAt, Instant expiresAt,
                            Instant lastUsedAt) {
        static TokenView of(McpToken t) {
            return new TokenView(t.getId(), t.getName(), List.copyOf(t.scopeSet()), t.getCreatedAt(), t.getExpiresAt(),
                    t.getLastUsedAt());
        }
    }

    /** The new token's details plus {@code token}, the secret, shown only in this response. */
    public record CreatedView(TokenView details, String token) {}

    /** Newest first; secrets are never returned. */
    @GetMapping
    public List<TokenView> list(Principal principal) {
        User user = users.findByUsername(principal.getName()).orElseThrow();
        return tokens.findByUserIdOrderByCreatedAtDesc(user.getId()).stream().map(TokenView::of).toList();
    }

    /** "admin" is refused unless the user is an admin; "write" and "admin" include "read". At most 10 tokens. */
    @PostMapping
    @Transactional
    public ResponseEntity<?> create(@Valid @RequestBody CreateRequest req, Principal principal) {
        User user = users.findByUsername(principal.getName()).orElseThrow();
        if (!limiter.tryAcquire("mcp-token-create:" + user.getId(), 10, Duration.ofHours(1))) {
            return ResponseEntity.status(HttpStatus.TOO_MANY_REQUESTS).body(Map.of("error", "Too many new tokens; try later."));
        }
        Set<String> scopes = new LinkedHashSet<>(req.scopes());
        if (scopes.contains(McpPrincipal.ADMIN) && !userDetails.isAdmin(user.getUsername())) {
            return ResponseEntity.status(HttpStatus.FORBIDDEN).body(Map.of("error", "Only admins can create admin tokens."));
        }
        scopes.add(McpPrincipal.READ);
        if (tokens.countByUserId(user.getId()) >= McpTokenService.MAX_TOKENS_PER_USER) {
            return ResponseEntity.badRequest().body(Map.of("error", "You already have 10 tokens; revoke one first."));
        }
        McpTokenService.Created created = service.create(user, req.name().trim(), scopes, req.days() == null ? 90 : req.days());
        return ResponseEntity.status(HttpStatus.CREATED).body(new CreatedView(TokenView.of(created.token()), created.secret()));
    }

    /** Revoking deletes the token; assistants using it stop working at once. */
    @DeleteMapping("/{id}")
    @Transactional
    public ResponseEntity<Void> revoke(@PathVariable Long id, Principal principal) {
        User user = users.findByUsername(principal.getName()).orElseThrow();
        return tokens.findById(id)
                .filter(t -> t.getUser().getId().equals(user.getId()))
                .map(t -> {
                    tokens.delete(t);
                    return ResponseEntity.noContent().<Void>build();
                })
                .orElse(ResponseEntity.notFound().build());
    }
}
