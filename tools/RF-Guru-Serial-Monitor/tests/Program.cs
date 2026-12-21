using RfGuruSerialMonitor;
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;

internal static class Program
{
    private static int passed;

    private static int Main()
    {
        try
        {
            ParserSeparatesTxAndRx();
            ParserReadsBaudRate();
            ParserReadsDtrAndRts();
            RedactorMasksPersonalData();
            RedactorMasksCustomBinaryValue();
            ExportNeverLeaksKnownSecrets();
            Console.WriteLine("PASS: " + passed + " offline tests");
            return 0;
        }
        catch (Exception exception)
        {
            Console.Error.WriteLine("FAIL: " + exception.Message);
            Console.Error.WriteLine(exception);
            return 1;
        }
    }

    private static void ParserSeparatesTxAndRx()
    {
        var parser = new TsharkLineParser();
        string txLine = "1765101600.123\t5\t0x02\t48656c6c6f\t\t\t\t\t";
        CaptureEvent tx = Single(parser.Parse(txLine));
        Equal(CaptureDirection.Tx, tx.Direction, "TX direction");
        Equal("Hello", Encoding.ASCII.GetString(tx.Data), "TX payload");
        Equal(123, tx.Timestamp.Millisecond, "millisecond timestamp");

        string rxLine = "1765101600.456\t5\t0x81\t\t4f4b0d0a\t\t\t\t";
        CaptureEvent rx = Single(parser.Parse(rxLine));
        Equal(CaptureDirection.Rx, rx.Direction, "RX direction");
        Equal("OK\r\n", Encoding.ASCII.GetString(rx.Data), "RX payload");
        Equal(456, rx.Timestamp.Millisecond, "RX millisecond timestamp");
        Pass();
    }

    private static void ParserReadsBaudRate()
    {
        var parser = new TsharkLineParser();
        string line = "1765101601.001\t5\t0x00\t\t\t0x20\t0\t00c20100000008\t";
        CaptureEvent item = Single(parser.Parse(line));
        Equal(CaptureDirection.Control, item.Direction, "baud direction");
        Equal(115200, item.BaudRate, "baud value");
        Pass();
    }

    private static void ParserReadsDtrAndRts()
    {
        var parser = new TsharkLineParser();
        CaptureEvent both = Single(parser.Parse("1765101602.001\t5\t0\t\t\t0x22\t3\t\t"));
        Equal(true, both.Dtr, "DTR on");
        Equal(true, both.Rts, "RTS on");
        CaptureEvent neither = Single(parser.Parse("1765101602.002\t5\t0\t\t\t34\t0\t\t"));
        Equal(false, neither.Dtr, "DTR off");
        Equal(false, neither.Rts, "RTS off");
        Pass();
    }

    private static void RedactorMasksPersonalData()
    {
        string raw = "email=person@example.org mac=44:BD:8D:6E:43:E0 authorization=Bearer abcdefghijklmnopqrstuvwxyz token=0123456789abcdef01234567";
        RedactedPayload result = new PrivacyRedactor(Array.Empty<string>()).Redact(Encoding.ASCII.GetBytes(raw));
        True(result.WasRedacted, "automatic redaction marker");
        NotContains(result.Ascii, "person@example.org", "email redaction");
        NotContains(result.Ascii, "44:BD:8D:6E:43:E0", "MAC redaction");
        NotContains(result.Ascii, "abcdefghijklmnopqrstuvwxyz", "authorization redaction");
        NotContains(result.Hex, "44 3A 42 44", "HEX redaction");
        Pass();
    }

    private static void RedactorMasksCustomBinaryValue()
    {
        byte[] raw = { 0x01, 0x44, 0xBD, 0x8D, 0x6E, 0x43, 0xE0, 0x02 };
        RedactedPayload result = new PrivacyRedactor(new[] { "44:BD:8D:6E:43:E0" }).Redact(raw);
        Equal("01 XX XX XX XX XX XX 02", result.Hex, "custom binary mask");
        Pass();
    }

    private static void ExportNeverLeaksKnownSecrets()
    {
        string directory = Path.Combine(Path.GetTempPath(), "rf-guru-monitor-test-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(directory);
        try
        {
            var data = new List<CaptureEvent>
            {
                new CaptureEvent
                {
                    Timestamp = DateTimeOffset.Now,
                    Direction = CaptureDirection.Tx,
                    Data = Encoding.ASCII.GetBytes("serial=PRIVATE123 token=abcdefghijklmnopqrstuvwx"),
                    Description = "test"
                }
            };
            string textPath = Path.Combine(directory, "capture.txt");
            string hexPath = Path.Combine(directory, "capture.hex");
            var redactor = new PrivacyRedactor(new[] { "PRIVATE123" });
            LogExporter.SaveText(textPath, data, redactor, "COM12", "USBPcap1");
            LogExporter.SaveHex(hexPath, data, redactor, "COM12", "USBPcap1");
            string text = File.ReadAllText(textPath);
            string hex = File.ReadAllText(hexPath);
            NotContains(text, "PRIVATE123", "TXT custom secret leak");
            NotContains(text, "abcdefghijklmnopqrstuvwx", "TXT token leak");
            NotContains(hex, "50 52 49 56 41 54 45", "HEX custom secret leak");
            True(text.Contains("MASKED"), "TXT masked marker");
            True(hex.Contains("MASKED"), "HEX masked marker");
        }
        finally
        {
            Directory.Delete(directory, true);
        }
        Pass();
    }

    private static CaptureEvent Single(IReadOnlyList<CaptureEvent> items)
    {
        Equal(1, items.Count, "single event count");
        return items[0];
    }

    private static void Equal<T>(T expected, T actual, string label)
    {
        if (!EqualityComparer<T>.Default.Equals(expected, actual))
            throw new InvalidOperationException(label + ": expected " + expected + ", got " + actual);
    }

    private static void True(bool condition, string label)
    {
        if (!condition)
            throw new InvalidOperationException(label + ": condition is false");
    }

    private static void NotContains(string text, string value, string label)
    {
        if (text.IndexOf(value, StringComparison.OrdinalIgnoreCase) >= 0)
            throw new InvalidOperationException(label + ": sensitive value is present");
    }

    private static void Pass() => passed++;
}
