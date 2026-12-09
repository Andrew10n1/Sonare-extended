package com.example.domain.language

import org.junit.Assert.assertEquals
import org.junit.Test

class RetentionDefaultsTest {
    @Test fun levelDefaultUsedWithoutUserPref() {
        assertEquals(0.9f, RetentionDefaults.effective(null, CefrLevel.A1), 1e-6f)
        assertEquals(0.85f, RetentionDefaults.effective(null, CefrLevel.B2), 1e-6f)
        assertEquals(0.85f, RetentionDefaults.effective(null, CefrLevel.C1), 1e-6f)
    }
    @Test fun userPrefWinsAndIsClamped() {
        assertEquals(0.8f, RetentionDefaults.effective(0.8f, CefrLevel.A1), 1e-6f)
        assertEquals(0.97f, RetentionDefaults.effective(0.99f, CefrLevel.C1), 1e-6f)
        assertEquals(0.72f, RetentionDefaults.effective(0.5f, CefrLevel.A2), 1e-6f)
    }
}
