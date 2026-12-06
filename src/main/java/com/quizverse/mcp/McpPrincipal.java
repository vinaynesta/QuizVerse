package com.quizverse.mcp;

import java.security.Principal;
import java.util.Set;

/**
 * Who is calling /mcp: an anonymous caller (public tools only) or the owner of a personal access token with its
 * scopes. {@code admin} is true only when the token has the admin scope and the user is still an admin.
 */
public record McpPrincipal(Long tokenId, String username, Set<String> scopes, boolean admin) {

    public static final String READ = "read";
    public static final String WRITE = "write";
    public static final String ADMIN = "admin";

    public static McpPrincipal anonymous() {
        return new McpPrincipal(null, null, Set.of(), false);
    }

    public boolean signedIn() {
        return username != null;
    }

    public boolean has(String scope) {
        if (scope == null) return true;
        if (ADMIN.equals(scope)) return admin;
        return signedIn() && scopes.contains(scope);
    }

    /** The java.security.Principal the existing controllers expect, or null when anonymous. */
    public Principal principal() {
        return signedIn() ? () -> username : null;
    }
}
