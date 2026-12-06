package com.quizverse.mcp;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.quizverse.controller.AuthController;
import com.quizverse.controller.StreakController;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * MCP resources: the exam catalog, the practice topic list, one practice topic's questions (without answers; check
 * them with the check_practice_answer tool) and, signed in, the caller's profile.
 */
@Component
public class McpResources {

    private static final int POOL_PREVIEW = 100;
    private static final Pattern EXAM = Pattern.compile("quizverse://exams/([a-z0-9-]{1,64})");
    private static final Pattern TOPIC = Pattern.compile("quizverse://topics/([a-z0-9-]{1,64})/([a-z0-9-]{1,64})");

    /** Raised for an unknown URI; the controller turns it into JSON-RPC error -32002. */
    public static class NotFound extends RuntimeException {
        public NotFound(String uri) {
            super("Resource not found: " + uri);
        }
    }

    private final ObjectMapper json;
    private final PracticeData data;
    private final AuthController auth;
    private final StreakController streak;

    public McpResources(ObjectMapper json, PracticeData data, AuthController auth, StreakController streak) {
        this.json = json;
        this.data = data;
        this.auth = auth;
        this.streak = streak;
    }

    public List<ObjectNode> list(McpPrincipal who) {
        List<ObjectNode> out = new ArrayList<>();
        out.add(resource("quizverse://exams", "exams", "Exams", "Every exam with its stages and sections (no answers)."));
        out.add(resource("quizverse://topics", "topics", "Practice topics", "Practice subjects and topics with question counts."));
        if (who.has(McpPrincipal.READ)) {
            out.add(resource("quizverse://me/profile", "my-profile", "My profile", "Your account, streak and daily goal."));
        }
        return out;
    }

    public List<ObjectNode> templates() {
        return List.of(
                template("quizverse://exams/{examId}", "exam", "One exam", "One exam's stages, sections and quiz counts."),
                template("quizverse://topics/{subject}/{topic}", "practice-topic", "Practice topic",
                        "Up to " + POOL_PREVIEW + " questions of one practice topic, without answers."));
    }

    /** The resource's contents as JSON text. */
    public ObjectNode read(String uri, McpPrincipal who) throws Exception {
        JsonNode body;
        if ("quizverse://exams".equals(uri)) {
            ArrayNode exams = json.createArrayNode();
            for (JsonNode e : data.index().path("exams")) exams.add(stripQuizFiles(e));
            body = exams;
        } else if ("quizverse://topics".equals(uri)) {
            body = data.topics();
        } else if ("quizverse://me/profile".equals(uri) && who.has(McpPrincipal.READ)) {
            body = json.valueToTree(Map.of("user", auth.me(who.principal()), "streak", streak.streak(who.principal())));
        } else {
            Matcher m = EXAM.matcher(uri);
            Matcher t = TOPIC.matcher(uri);
            if (m.matches() && data.exam(m.group(1)) != null) {
                body = stripQuizFiles(data.exam(m.group(1)));
            } else if (t.matches() && !data.pool(t.group(1), t.group(2)).isEmpty()) {
                List<JsonNode> pool = data.pool(t.group(1), t.group(2));
                ObjectNode o = json.createObjectNode();
                o.put("subject", t.group(1));
                o.put("topic", t.group(2));
                o.put("total", pool.size());
                o.put("note", "Answers are left out; check with the check_practice_answer tool. Use get_practice_questions for more.");
                ArrayNode qs = o.putArray("questions");
                for (JsonNode q : pool.subList(0, Math.min(POOL_PREVIEW, pool.size()))) {
                    ObjectNode b = qs.addObject();
                    for (String f : List.of("id", "level", "question", "options")) b.set(f, q.path(f));
                    b.put("needsReview", q.path("needsReview").asBoolean(false));
                }
                body = o;
            } else {
                throw new NotFound(uri);
            }
        }
        ObjectNode content = json.createObjectNode();
        content.put("uri", uri);
        content.put("mimeType", "application/json");
        content.put("text", json.writerWithDefaultPrettyPrinter().writeValueAsString(body));
        return content;
    }

    private JsonNode stripQuizFiles(JsonNode exam) {
        ObjectNode copy = exam.deepCopy();
        for (JsonNode st : copy.path("stages")) {
            for (JsonNode sec : st.path("sections")) {
                for (JsonNode lv : sec.path("levels")) {
                    ((ObjectNode) lv).put("quizzes", lv.path("quizzes").size());
                }
            }
        }
        return copy;
    }

    private ObjectNode resource(String uri, String name, String title, String description) {
        ObjectNode r = json.createObjectNode();
        r.put("uri", uri);
        r.put("name", name);
        r.put("title", title);
        r.put("description", description);
        r.put("mimeType", "application/json");
        return r;
    }

    private ObjectNode template(String uriTemplate, String name, String title, String description) {
        ObjectNode r = json.createObjectNode();
        r.put("uriTemplate", uriTemplate);
        r.put("name", name);
        r.put("title", title);
        r.put("description", description);
        r.put("mimeType", "application/json");
        return r;
    }
}
