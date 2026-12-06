package com.quizverse.demo;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.quizverse.mcp.PracticeData;
import com.quizverse.model.Contest;
import com.quizverse.repository.ContestRepository;
import com.quizverse.service.QuizCatalog;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockHttpSession;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/** The MCP server at /mcp: protocol handling, public tools, personal access tokens, scopes, admin tools and guards. */
@SpringBootTest
@AutoConfigureMockMvc
class McpServerTests {

	@Autowired
	private MockMvc mvc;

	@Autowired
	private ObjectMapper json;

	@Autowired
	private PracticeData data;

	@Autowired
	private QuizCatalog catalog;

	@Autowired
	private ContestRepository contests;

	private int ids;

	private JsonNode rpc(String method, String params, String token) throws Exception {
		MvcResult r = mvc.perform(mcp(method, params, token)).andExpect(status().isOk()).andReturn();
		return json.readTree(r.getResponse().getContentAsString());
	}

	private MockHttpServletRequestBuilder mcp(String method, String params, String token) {
		MockHttpServletRequestBuilder b = post("/mcp").contentType(MediaType.APPLICATION_JSON)
				.accept(MediaType.APPLICATION_JSON, MediaType.TEXT_EVENT_STREAM)
				.content("{\"jsonrpc\":\"2.0\",\"id\":" + (++ids) + ",\"method\":\"" + method + "\",\"params\":" + params + "}");
		return token == null ? b : b.header("Authorization", "Bearer " + token);
	}

	private JsonNode call(String tool, String args, String token) throws Exception {
		JsonNode r = rpc("tools/call", "{\"name\":\"" + tool + "\",\"arguments\":" + args + "}", token);
		assertThat(r.has("error")).as(r.toString()).isFalse();
		return r.path("result");
	}

	private List<String> toolNames(String token) throws Exception {
		List<String> names = new ArrayList<>();
		rpc("tools/list", "{}", token).path("result").path("tools").forEach(t -> names.add(t.path("name").asText()));
		return names;
	}

	private MockHttpSession login(String username) throws Exception {
		MockHttpSession session = new MockHttpSession();
		int created = mvc.perform(post("/api/auth/register").session(session).with(csrf()).contentType(MediaType.APPLICATION_JSON)
						.content("""
								{"username":"%s","email":"%s@example.com","displayName":"X","password":"secret123"}"""
								.formatted(username, username)))
				.andReturn().getResponse().getStatus();
		if (created != 201) {
			mvc.perform(post("/api/auth/login").session(session).with(csrf()).contentType(MediaType.APPLICATION_JSON)
							.content("{\"login\":\"%s\",\"password\":\"secret123\"}".formatted(username)))
					.andExpect(status().isOk());
		}
		return session;
	}

	private String token(MockHttpSession session, String scopes) throws Exception {
		MvcResult r = mvc.perform(post("/api/me/mcp-tokens").session(session).with(csrf()).contentType(MediaType.APPLICATION_JSON)
						.content("{\"name\":\"Claude\",\"scopes\":" + scopes + ",\"days\":30}"))
				.andExpect(status().isCreated()).andReturn();
		JsonNode body = json.readTree(r.getResponse().getContentAsString());
		assertThat(body.path("token").asText()).startsWith("qvm_");
		return body.path("token").asText();
	}

	/** A practice question with its answer, straight from the pools. */
	private JsonNode someQuestion() {
		JsonNode topic = data.topics().path("subjects").get(0).path("topics").get(0);
		String[] parts = topic.path("file").asText().replace("topics/", "").replace(".json", "").split("/");
		return data.pool(parts[0], parts[1]).get(0);
	}

	@Test
	void speaksTheProtocol() throws Exception {
		JsonNode init = rpc("initialize", """
				{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"test","version":"1"}}""", null);
		assertThat(init.path("result").path("protocolVersion").asText()).isEqualTo("2025-06-18");
		assertThat(init.path("result").path("serverInfo").path("name").asText()).isEqualTo("quizverse");
		assertThat(init.path("result").path("capabilities").has("tools")).isTrue();
		// An unknown version gets the newest one we support; no session id is handed out (stateless).
		MvcResult r = mvc.perform(mcp("initialize", "{\"protocolVersion\":\"1999-01-01\"}", null)).andExpect(status().isOk()).andReturn();
		assertThat(json.readTree(r.getResponse().getContentAsString()).path("result").path("protocolVersion").asText()).isEqualTo("2025-11-25");
		assertThat(r.getResponse().getHeader("Mcp-Session-Id")).isNull();

		mvc.perform(post("/mcp").contentType(MediaType.APPLICATION_JSON)
				.content("{\"jsonrpc\":\"2.0\",\"method\":\"notifications/initialized\"}")).andExpect(status().isAccepted());
		mvc.perform(get("/mcp")).andExpect(status().isMethodNotAllowed());
		mvc.perform(post("/mcp").contentType(MediaType.APPLICATION_JSON).content("[{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"ping\"}]"))
				.andExpect(status().isBadRequest());
		mvc.perform(post("/mcp").contentType(MediaType.APPLICATION_JSON).content("{not json")).andExpect(status().isBadRequest());
		mvc.perform(mcp("ping", "{}", null).header("MCP-Protocol-Version", "2000-01-01")).andExpect(status().isBadRequest());
		assertThat(rpc("ping", "{}", null).path("result").isObject()).isTrue();
		assertThat(rpc("nope/nothing", "{}", null).path("error").path("code").asInt()).isEqualTo(-32601);
		assertThat(rpc("tools/call", "{\"name\":\"no_such_tool\",\"arguments\":{}}", null).path("error").path("code").asInt()).isEqualTo(-32602);
		// Browser pages from other sites are refused (DNS rebinding); local tools and plain clients are fine.
		mvc.perform(mcp("ping", "{}", null).header("Origin", "https://evil.example")).andExpect(status().isForbidden());
		mvc.perform(mcp("ping", "{}", null).header("Origin", "http://localhost:6274")).andExpect(status().isOk());
	}

	@Test
	void publicToolsWorkWithoutAnAccount() throws Exception {
		List<String> names = toolNames(null);
		assertThat(names).contains("list_exams", "get_exam_pattern", "get_practice_questions", "check_practice_answer",
				"search_questions", "get_leaderboard", "list_contests");
		assertThat(names).doesNotContain("get_my_history", "save_practice_attempt", "list_open_reports");

		JsonNode exams = call("list_exams", "{\"query\":\"rbi\"}", null).path("structuredContent").path("exams");
		assertThat(exams.toString()).contains("rbi-grade-a").doesNotContain(".json");
		JsonNode pattern = call("get_exam_pattern", "{\"examId\":\"ssb-oir\"}", null).path("structuredContent");
		assertThat(pattern.path("negativeMarking").asDouble()).isZero();
		assertThat(pattern.path("stages").get(0).path("fullMocksPerLevel").path("easy").asInt()).isEqualTo(10);

		JsonNode qs = call("get_practice_questions", "{\"subject\":\"quant\",\"level\":\"easy\",\"count\":3,\"seed\":7}", null)
				.path("structuredContent").path("questions");
		assertThat(qs).hasSize(3);
		qs.forEach(q -> assertThat(q.has("answer") || q.has("explanation")).isFalse());

		JsonNode q = someQuestion();
		int answer = q.path("answer").asInt();
		JsonNode right = call("check_practice_answer", "{\"questionId\":\"%s\",\"choice\":%d}".formatted(q.path("id").asText(), answer), null);
		assertThat(right.path("structuredContent").path("correct").asBoolean()).isTrue();
		JsonNode wrong = call("check_practice_answer", "{\"questionId\":\"%s\",\"choice\":%d}".formatted(q.path("id").asText(), answer == 0 ? 1 : 0), null);
		assertThat(wrong.path("structuredContent").path("correct").asBoolean()).isFalse();
		assertThat(wrong.path("structuredContent").path("correctIndex").asInt()).isEqualTo(answer);

		JsonNode bad = call("check_practice_answer", "{\"questionId\":\"not-an-id\",\"choice\":0}", null);
		assertThat(bad.path("isError").asBoolean()).isTrue();
		assertThat(call("search_questions", "{\"query\":\"interest\",\"limit\":5}", null).path("structuredContent").path("total").asInt()).isPositive();
		assertThat(call("get_leaderboard", "{\"type\":\"weekly\"}", null).path("isError").asBoolean()).isFalse();
		// Personal tools are refused without a token, with a hint.
		JsonNode refused = call("get_my_history", "{}", null);
		assertThat(refused.path("isError").asBoolean()).isTrue();
		assertThat(refused.path("content").get(0).path("text").asText()).contains("profile page");

		JsonNode resources = rpc("resources/list", "{}", null).path("result").path("resources");
		assertThat(resources.toString()).contains("quizverse://exams").doesNotContain("me/profile");
		String text = rpc("resources/read", "{\"uri\":\"quizverse://exams/rbi-grade-a\"}", null)
				.path("result").path("contents").get(0).path("text").asText();
		assertThat(text).contains("RBI Grade A").doesNotContain("rbi-grade-a/paper-1/reasoning/easy-1.json");
		assertThat(rpc("resources/read", "{\"uri\":\"quizverse://nope\"}", null).path("error").path("code").asInt()).isEqualTo(-32002);
		JsonNode prompt = rpc("prompts/get", "{\"name\":\"daily-practice\",\"arguments\":{\"exam\":\"ibps-po\"}}", null);
		assertThat(prompt.path("result").path("messages").get(0).path("content").path("text").asText()).contains("ibps-po");
		assertThat(rpc("prompts/get", "{\"name\":\"explain-question\",\"arguments\":{}}", null).path("error").path("code").asInt()).isEqualTo(-32602);
	}

	@Test
	void personalAccessTokensUnlockYourOwnTools() throws Exception {
		MockHttpSession session = login("mcp_learner");
		String readOnly = token(session, "[\"read\"]");
		String writer = token(session, "[\"write\"]");

		assertThat(toolNames(readOnly)).contains("get_my_history", "get_due_reviews").doesNotContain("save_practice_attempt");
		assertThat(toolNames(writer)).contains("save_practice_attempt", "add_bookmark").doesNotContain("list_open_reports");

		JsonNode q = someQuestion();
		String id = q.path("id").asText();
		int answer = q.path("answer").asInt();
		JsonNode denied = call("save_practice_attempt", "{\"answers\":[{\"questionId\":\"%s\",\"choice\":0}]}".formatted(id), readOnly);
		assertThat(denied.path("isError").asBoolean()).isTrue();

		JsonNode saved = call("save_practice_attempt", """
				{"title":"Drill","answers":[{"questionId":"%s","choice":%d,"seconds":20}]}""".formatted(id, (answer + 1) % 4), writer)
				.path("structuredContent");
		assertThat(saved.path("attempt").path("kind").asText()).isEqualTo("custom");
		assertThat(saved.path("attempt").path("verified").asBoolean()).isFalse();
		assertThat(saved.path("results").get(0).path("correct").asBoolean()).isFalse();

		JsonNode history = call("get_my_history", "{}", readOnly).path("structuredContent");
		assertThat(history.path("total").asInt()).isEqualTo(1);
		assertThat(history.path("items").get(0).path("quizTitle").asText()).isEqualTo("AI assistant practice: Drill");
		JsonNode mistakes = call("get_my_mistakes", "{}", readOnly).path("structuredContent");
		assertThat(mistakes.path("items").get(0).path("question").path("id").asText()).isEqualTo(id);
		assertThat(mistakes.toString()).doesNotContain("\"explanation\"");

		assertThat(call("add_bookmark", "{\"questionId\":\"%s\"}".formatted(id), writer).path("isError").asBoolean()).isFalse();
		assertThat(call("list_bookmarks", "{}", readOnly).path("structuredContent").path("total").asInt()).isEqualTo(1);
		assertThat(call("set_daily_goal", "{\"goal\":4}", writer).path("structuredContent").path("goal").asInt()).isEqualTo(4);
		assertThat(call("set_daily_goal", "{\"goal\":40}", writer).path("isError").asBoolean()).isTrue();
		assertThat(rpc("resources/list", "{}", readOnly).path("result").toString()).contains("quizverse://me/profile");

		// Using a token a lot doesn't use up the user's allowance for creating tokens (separate rate-limit keys).
		for (int i = 0; i < 12; i++) rpc("ping", "{}", readOnly);
		token(session, "[\"read\"]");

		// Tokens are listed without secrets, and revoking one stops it at once.
		MvcResult list = mvc.perform(get("/api/me/mcp-tokens").session(session)).andExpect(status().isOk()).andReturn();
		String listing = list.getResponse().getContentAsString();
		assertThat(listing).contains("Claude").doesNotContain("qvm_");
		long tokenId = -1;
		for (JsonNode t : json.readTree(listing)) {
			if (t.path("scopes").toString().contains("write")) tokenId = t.path("id").asLong();
		}
		mvc.perform(delete("/api/me/mcp-tokens/" + tokenId).session(session).with(csrf())).andExpect(status().isNoContent());
		mvc.perform(mcp("tools/list", "{}", writer)).andExpect(status().isUnauthorized())
				.andExpect(header().string("WWW-Authenticate", org.hamcrest.Matchers.containsString("invalid_token")));
		mvc.perform(mcp("tools/list", "{}", "qvm_madeup")).andExpect(status().isUnauthorized());
		// Another user can't revoke someone else's token.
		MockHttpSession other = login("mcp_other");
		long readId = json.readTree(mvc.perform(get("/api/me/mcp-tokens").session(session)).andReturn().getResponse()
				.getContentAsString()).get(0).path("id").asLong();
		mvc.perform(delete("/api/me/mcp-tokens/" + readId).session(other).with(csrf())).andExpect(status().isNotFound());
		// Creating tokens needs a login.
		mvc.perform(post("/api/me/mcp-tokens").with(csrf()).contentType(MediaType.APPLICATION_JSON)
				.content("{\"name\":\"x\",\"scopes\":[\"read\"]}")).andExpect(status().isUnauthorized());
	}

	@Test
	void adminToolsNeedAnAdminToken() throws Exception {
		MockHttpSession user = login("mcp_plain");
		mvc.perform(post("/api/me/mcp-tokens").session(user).with(csrf()).contentType(MediaType.APPLICATION_JSON)
				.content("{\"name\":\"x\",\"scopes\":[\"admin\"]}")).andExpect(status().isForbidden());

		String admin = token(login("admin_user"), "[\"write\",\"admin\"]");
		assertThat(toolNames(admin)).contains("list_open_reports", "list_draft_questions", "propose_question_edit");
		JsonNode drafts = call("list_draft_questions", "{\"subject\":\"banking\",\"limit\":2}", admin).path("structuredContent");
		assertThat(drafts.path("items")).hasSize(2);
		assertThat(drafts.path("items").get(0).path("draft").asBoolean()).isTrue();

		String qid = drafts.path("items").get(0).path("id").asText();
		JsonNode full = call("get_question_full", "{\"questionId\":\"%s\"}".formatted(qid), admin).path("structuredContent");
		assertThat(full.has("answer")).isTrue();
		JsonNode edit = call("propose_question_edit", """
				{"questionId":"%s","explanation":"Checked and clarified.","note":"MCP test"}""".formatted(qid), admin);
		assertThat(edit.path("isError").asBoolean()).as(edit.toString()).isFalse();
		assertThat(edit.path("structuredContent").path("editedBy").asText()).isEqualTo("admin_user");
		JsonNode badEdit = call("propose_question_edit", """
				{"questionId":"%s","options":["1","1"],"answer":0}""".formatted(qid), admin);
		assertThat(badEdit.path("isError").asBoolean()).isTrue();
		assertThat(call("discard_question_edit", "{\"questionId\":\"%s\"}".formatted(qid), admin).path("isError").asBoolean()).isFalse();
	}

	@Test
	void answersInALiveContestAreWithheld() throws Exception {
		String key = "ibps-clerk/prelims/english/easy/0";
		String qid = catalog.find(key).parts().get(0).ids().get(0);
		Contest c = new Contest();
		c.setTitle("Live MCP test");
		c.setQuizKey(key);
		c.setStartsAt(Instant.now().minus(5, ChronoUnit.MINUTES));
		c.setMinutes(60);
		contests.save(c);
		try {
			JsonNode r = call("check_practice_answer", "{\"questionId\":\"%s\",\"choice\":0}".formatted(qid), null);
			assertThat(r.path("isError").asBoolean()).isTrue();
			assertThat(r.path("content").get(0).path("text").asText()).contains("live contest");
		} finally {
			contests.delete(c);
		}
		JsonNode after = call("check_practice_answer", "{\"questionId\":\"%s\",\"choice\":0}".formatted(qid), null);
		assertThat(after.path("isError").asBoolean()).isFalse();
	}
}
