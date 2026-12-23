package ckms;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ExportFormatTest {
    private ExportFormat exportFormat;

    @BeforeEach
    public void setUp() {
        exportFormat = new ExportFormat("exportFormat1");
    }

    @Test
    public void testGetExportFormatID() {
        assertEquals("exportFormat1", exportFormat.getExportFormatID());
    }

    @Test
    public void testSetExportFormatID() {
        exportFormat.setExportFormatID("exportFormat2");
        assertEquals("exportFormat2", exportFormat.getExportFormatID());
    }
}
