package com.quizverse.security;

import org.junit.jupiter.api.Test;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class QuizTimerTest {

    /** A clock the test moves forward by hand. */
    static final class MutableClock extends Clock {
        private Instant now = Instant.parse("2026-11-29T10:00:00Z");

        void advance(Duration d) {
            now = now.plus(d);
        }

        @Override public ZoneId getZone() { return ZoneId.of("UTC"); }
        @Override public Clock withZone(ZoneId zone) { return this; }
        @Override public Instant instant() { return now; }
    }

    private final MutableClock clock = new MutableClock();
    private final QuizTimer timer = new QuizTimer("test-signing-key-for-unit-tests-only", clock);

    @Test
    void extraTimeIsSignedIntoTheStartToken() {
        QuizTimer.Start normal = timer.readStart(timer.start("ibps-clerk/prelims/reasoning/easy/0", false));
        QuizTimer.Start extra = timer.readStart(timer.start("ibps-clerk/prelims/reasoning/easy/0", true));
        assertNotNull(normal);
        assertFalse(normal.extraTime());
        assertTrue(extra.extraTime());
        assertEquals("ibps-clerk/prelims/reasoning/easy/0", extra.quizKey());
    }

    @Test
    void theExtraTimeFlagCannotBeRemovedFromAToken() {
        String token = timer.start("ibps-clerk/prelims/reasoning/easy/0", true);
        // Strip the "|x" from the signed body and keep the old signature: it must no longer verify.
        String encoded = token.substring(0, token.indexOf('.'));
        String body = new String(java.util.Base64.getUrlDecoder().decode(encoded), java.nio.charset.StandardCharsets.UTF_8);
        String stripped = java.util.Base64.getUrlEncoder().withoutPadding()
                .encodeToString(body.substring(0, body.length() - 2).getBytes(java.nio.charset.StandardCharsets.UTF_8));
        assertNull(timer.readStart(stripped + token.substring(token.indexOf('.'))));
    }

    @Test
    void extraTimeAddsAThirdToTheLimit() {
        assertEquals(10, timer.limitMinutes(10, false));
        assertEquals(13, timer.limitMinutes(10, true));
        assertEquals(120, timer.limitMinutes(90, true));
    }

    @Test
    void theLongerLimitOnlyCountsForAnExtraTimeStart() {
        // A 10-minute quiz: 13 minutes in is over the normal limit (10 + 90 s grace) but inside the extra one.
        QuizTimer.Start normal = timer.readStart(timer.start("k/s/sec/l/0", false));
        QuizTimer.Start extra = timer.readStart(timer.start("k/s/sec/l/0", true));
        clock.advance(Duration.ofMinutes(13));
        assertFalse(timer.onTime(normal, 10));
        assertTrue(timer.onTime(extra, 10));
        // Even extra time has an end.
        clock.advance(Duration.ofMinutes(5));
        assertFalse(timer.onTime(extra, 10));
    }
}
