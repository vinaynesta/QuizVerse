package com.quizverse.mcp;

import com.quizverse.model.McpToken;
import com.quizverse.model.User;
import com.quizverse.repository.McpTokenRepository;
import com.quizverse.security.AppUserDetailsService;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
import java.util.HexFormat;
import java.util.List;
import java.util.Optional;
import java.util.Set;

/** Creates and checks MCP personal access tokens. A token is "qvm_" plus 32 random bytes; only its SHA-256 is stored. */
@Service
public class McpTokenService {

    public static final String PREFIX = "qvm_";
    public static final List<String> SCOPES = List.of(McpPrincipal.READ, McpPrincipal.WRITE, McpPrincipal.ADMIN);
    public static final int MAX_TOKENS_PER_USER = 10;

    private final McpTokenRepository tokens;
    private final AppUserDetailsService userDetails;
    private final Clock clock;
    private final SecureRandom random = new SecureRandom();

    public McpTokenService(McpTokenRepository tokens, AppUserDetailsService userDetails, Clock clock) {
        this.tokens = tokens;
        this.userDetails = userDetails;
        this.clock = clock;
    }

    /** The saved token and the secret, which is shown to the user once and never stored. */
    public record Created(McpToken token, String secret) {}

    @Transactional
    public Created create(User user, String name, Set<String> scopes, int days) {
        byte[] bytes = new byte[32];
        random.nextBytes(bytes);
        String secret = PREFIX + Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
        McpToken t = new McpToken();
        t.setUser(user);
        t.setName(name);
        t.setTokenHash(sha256(secret));
        t.setScopes(String.join(",", SCOPES.stream().filter(scopes::contains).toList()));
        t.setExpiresAt(clock.instant().plus(Duration.ofDays(days)));
        tokens.save(t);
        return new Created(t, secret);
    }

    /**
     * The caller for a bearer token, or empty when the token is unknown or expired. The admin scope only counts
     * while the user is still listed as an admin. last_used_at is updated at most every five minutes.
     */
    @Transactional
    public Optional<McpPrincipal> authenticate(String secret) {
        if (secret == null || !secret.startsWith(PREFIX) || secret.length() > 100) return Optional.empty();
        Instant now = clock.instant();
        return tokens.findByTokenHash(sha256(secret))
                .filter(t -> t.getExpiresAt().isAfter(now))
                .map(t -> {
                    if (t.getLastUsedAt() == null || t.getLastUsedAt().isBefore(now.minus(Duration.ofMinutes(5)))) {
                        t.setLastUsedAt(now);
                    }
                    String username = t.getUser().getUsername();
                    Set<String> scopes = t.scopeSet();
                    boolean admin = scopes.contains(McpPrincipal.ADMIN) && userDetails.isAdmin(username);
                    return new McpPrincipal(t.getId(), username, Set.copyOf(scopes), admin);
                });
    }

    static String sha256(String value) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}
