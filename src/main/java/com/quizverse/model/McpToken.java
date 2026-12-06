package com.quizverse.model;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

import java.time.Instant;
import java.util.Arrays;
import java.util.LinkedHashSet;
import java.util.Set;

/** A personal access token for the MCP server. Only the SHA-256 hash of the token is kept. */
@Entity
@Table(name = "mcp_token")
public class McpToken {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "user_id")
    private User user;

    @Column(nullable = false, length = 60)
    private String name;

    @Column(nullable = false, unique = true, length = 64)
    private String tokenHash;

    /** Comma-separated: read, write, admin. */
    @Column(nullable = false, length = 40)
    private String scopes;

    @Column(nullable = false)
    private Instant createdAt = Instant.now();

    @Column(nullable = false)
    private Instant expiresAt;

    private Instant lastUsedAt;

    public Long getId() { return id; }
    public User getUser() { return user; }
    public String getName() { return name; }
    public String getTokenHash() { return tokenHash; }
    public String getScopes() { return scopes; }
    public Instant getCreatedAt() { return createdAt; }
    public Instant getExpiresAt() { return expiresAt; }
    public Instant getLastUsedAt() { return lastUsedAt; }

    public Set<String> scopeSet() {
        return new LinkedHashSet<>(Arrays.asList(scopes.split(",")));
    }

    public void setUser(User user) { this.user = user; }
    public void setName(String name) { this.name = name; }
    public void setTokenHash(String tokenHash) { this.tokenHash = tokenHash; }
    public void setScopes(String scopes) { this.scopes = scopes; }
    public void setExpiresAt(Instant expiresAt) { this.expiresAt = expiresAt; }
    public void setLastUsedAt(Instant lastUsedAt) { this.lastUsedAt = lastUsedAt; }
}
