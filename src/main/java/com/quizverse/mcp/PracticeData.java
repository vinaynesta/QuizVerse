package com.quizverse.mcp;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.quizverse.model.Contest;
import com.quizverse.repository.ContestRepository;
import com.quizverse.service.QuizCatalog;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.io.InputStream;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * The published question data the MCP tools read: static/data/index.json (exams), topics.json (practice subjects and
 * topics) and the practice pools in static/data/topics/ (the same public files the practice pages use, answers
 * included). Pools are loaded on demand and a few dozen are kept in memory; the search index (one short line per
 * question) is built on first use. answer-keys.json is never read here.
 */
@Component
public class PracticeData {

    private static final int CACHED_TOPICS = 60;

    private final ObjectMapper json;
    private final QuizCatalog catalog;
    private final ContestRepository contests;
    private final Clock clock;
    private final JsonNode index;
    private final JsonNode topics;
    private final Map<String, String> questionTopics;
    private final Map<String, List<JsonNode>> cache = new LinkedHashMap<>(16, 0.75f, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<String, List<JsonNode>> eldest) {
            return size() > CACHED_TOPICS;
        }
    };
    private volatile List<Entry> searchIndex;

    /** One question in the search index. */
    public record Entry(String id, String subject, String topic, String level, String text, boolean draft) {}

    public PracticeData(ObjectMapper json, QuizCatalog catalog, ContestRepository contests, Clock clock) throws IOException {
        this.json = json;
        this.catalog = catalog;
        this.contests = contests;
        this.clock = clock;
        this.index = read("static/data/index.json");
        this.topics = read("static/data/topics.json");
        try (InputStream in = new ClassPathResource("static/data/question-topics.json").getInputStream()) {
            this.questionTopics = json.readValue(in, new TypeReference<Map<String, String>>() {});
        }
    }

    public JsonNode index() {
        return index;
    }

    public JsonNode topics() {
        return topics;
    }

    public JsonNode exam(String examId) {
        for (JsonNode e : index.path("exams")) {
            if (e.path("id").asText().equals(examId)) return e;
        }
        return null;
    }

    public JsonNode subject(String subjectId) {
        for (JsonNode s : topics.path("subjects")) {
            if (s.path("id").asText().equals(subjectId)) return s;
        }
        return null;
    }

    /** The questions of one practice topic, or an empty list when there is no such topic. */
    public List<JsonNode> pool(String subject, String topic) {
        String key = subject + "/" + topic;
        synchronized (cache) {
            List<JsonNode> hit = cache.get(key);
            if (hit != null) return hit;
        }
        JsonNode s = subject(subject);
        if (s == null) return List.of();
        String file = null;
        for (JsonNode t : s.path("topics")) {
            if (t.path("id").asText().equals(topic)) file = t.path("file").asText();
        }
        if (file == null || !file.matches("topics/[a-z0-9-]+/[a-z0-9-]+\\.json")) return List.of();
        List<JsonNode> list = new ArrayList<>();
        try {
            read("static/data/" + file).forEach(list::add);
        } catch (IOException e) {
            return List.of();
        }
        List<JsonNode> frozen = List.copyOf(list);
        synchronized (cache) {
            cache.put(key, frozen);
        }
        return frozen;
    }

    /** A practice question by id, with its answer and explanation, or null. */
    public JsonNode question(String id) {
        String where = questionTopics.get(id);
        if (where == null) return null;
        String[] parts = where.split("/", 2);
        for (JsonNode q : pool(parts[0], parts[1])) {
            if (q.path("id").asText().equals(id)) return q;
        }
        return null;
    }

    /** Every practice question, one short line each. Built once (about 46,000 lines). */
    public List<Entry> searchIndex() {
        List<Entry> idx = searchIndex;
        if (idx != null) return idx;
        synchronized (this) {
            if (searchIndex != null) return searchIndex;
            List<Entry> out = new ArrayList<>();
            for (JsonNode s : topics.path("subjects")) {
                for (JsonNode t : s.path("topics")) {
                    String file = t.path("file").asText();
                    try {
                        for (JsonNode q : read("static/data/" + file)) {
                            out.add(new Entry(q.path("id").asText(), q.path("subject").asText(), q.path("topic").asText(),
                                    q.path("level").asText(), q.path("question").asText().toLowerCase(Locale.ROOT),
                                    q.path("needsReview").asBoolean(false)));
                        }
                    } catch (IOException ignored) {
                        // A missing pool just isn't searchable.
                    }
                }
            }
            searchIndex = List.copyOf(out);
            return searchIndex;
        }
    }

    /**
     * Question ids in contests that are live now. Answers to these are withheld until the contest ends, even though
     * the practice pools are public, so an assistant can't be used to look up answers mid-contest.
     */
    public Set<String> liveContestQuestions() {
        Instant now = clock.instant();
        Set<String> ids = new HashSet<>();
        for (Contest c : contests.findByStartsAtAfterOrderByStartsAtAsc(now.minus(Duration.ofDays(2)))) {
            if (c.getStartsAt().isAfter(now) || !c.getEndsAt().isAfter(now)) continue;
            QuizCatalog.Quiz quiz = catalog.find(c.getQuizKey());
            if (quiz != null) quiz.parts().forEach(p -> ids.addAll(p.ids()));
        }
        return ids;
    }

    private JsonNode read(String path) throws IOException {
        try (InputStream in = new ClassPathResource(path).getInputStream()) {
            return json.readTree(in);
        }
    }
}
