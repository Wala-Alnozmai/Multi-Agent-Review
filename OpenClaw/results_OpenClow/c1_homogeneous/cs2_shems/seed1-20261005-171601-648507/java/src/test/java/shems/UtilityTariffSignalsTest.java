package shems;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

public class UtilityTariffSignalsTest {

    @Test
    void testGetSignals() {
        assertEquals("", new UtilityTariffSignals().getSignals());
    }
}
