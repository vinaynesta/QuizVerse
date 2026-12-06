package com.quizverse.repository;

import com.quizverse.model.McpToken;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;
import java.util.Optional;

public interface McpTokenRepository extends JpaRepository<McpToken, Long> {

    /** With its user, since every MCP request needs the username. */
    @Query("select t from McpToken t join fetch t.user where t.tokenHash = :tokenHash")
    Optional<McpToken> findByTokenHash(String tokenHash);

    List<McpToken> findByUserIdOrderByCreatedAtDesc(Long userId);

    long countByUserId(Long userId);
}
