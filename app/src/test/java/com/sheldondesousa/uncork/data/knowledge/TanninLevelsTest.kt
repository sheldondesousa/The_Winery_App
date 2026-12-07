package com.sheldondesousa.uncork.data.knowledge

import org.junit.Assert.*
import org.junit.Test

class TanninLevelsTest {
    @Test fun standardizesLegacyLevelsWithoutLosingAbsenceMeaning() {
        assertEquals("Low", TanninLevels.normalize("Smooth"))
        assertEquals("Medium", TanninLevels.normalize("Moderate"))
        assertEquals("High", TanninLevels.normalize("Very firm"))
        assertEquals("High", TanninLevels.normalize("Firm but velvety (softer than Cabernet Sauvignon)"))
        assertEquals("Unknown", TanninLevels.normalize(null))
        assertEquals("None", TanninLevels.normalize("None"))
        assertEquals("Not applicable", TanninLevels.normalize("Not applicable"))
    }
    @Test fun preservesRangesAndEvidenceSeparately() {
        assertEquals("Medium to High", TanninLevels.normalize("medium to high*"))
        assertTrue(TanninLevels.limitedEvidence("medium to high*"))
        assertEquals("Low to Medium", TanninLevels.fromText("low to medium tannins"))
    }
    @Test fun textureNegationAndConflictsCannotSilentlyChangeQuantity() {
        assertNull(TanninLevels.fromText("silky"))
        assertNull(TanninLevels.fromText("youthful"))
        assertNull(TanninLevels.fromText("not firm"))
        assertNull(TanninLevels.fromText("low tannin and high tannin"))
        assertNull(TanninLevels.fromText("low to medium tannin and high tannin"))
        assertEquals("High", TanninLevels.fromText("medium body and high tannin"))
        assertEquals("High", TanninLevels.fromText("high tannins but silky"))
        assertEquals("High", TanninLevels.fromText("firm but velvety"))
        assertEquals("None", TanninLevels.fromText("no tannins"))
    }
}
