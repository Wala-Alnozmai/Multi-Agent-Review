package shems;

// File: TariffSignalTest.java


import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.time.LocalDateTime;
import static org.junit.jupiter.api.Assertions.*;

public class TariffSignalTest {
    private TariffSignal tariffSignal;

    @BeforeEach
    public void setUp() {
        LocalDateTime time = LocalDateTime.now();
        tariffSignal = new TariffSignal("1", time, new BigDecimal("0.10"));
    }

    @Test
    public void testTariffSignalConstructor() {
        assertNotNull(tariffSignal);
        assertEquals("1", tariffSignal.getTariffSignalId());
        assertEquals(time, tariffSignal.getTime());
        assertEquals(new BigDecimal("0.10"), tariffSignal.getPrice());
    }

    // Add more tests for other methods in TariffSignal
}
