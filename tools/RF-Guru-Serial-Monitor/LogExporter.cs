using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;

namespace RfGuruSerialMonitor
{
    public static class LogExporter
    {
        public static void SaveText(string path, IEnumerable<CaptureEvent> events, PrivacyRedactor redactor,
            string port, string captureInterface)
        {
            using var writer = new StreamWriter(path, false, new UTF8Encoding(false));
            WriteHeader(writer, port, captureInterface, "TXT");
            foreach (CaptureEvent item in events)
            {
                RedactedPayload payload = redactor.Redact(item.Data);
                string marker = payload.WasRedacted ? " [MASKED]" : string.Empty;
                writer.WriteLine("{0:yyyy-MM-dd HH:mm:ss.fff zzz} {1,-4} {2}{3}",
                    item.Timestamp.ToLocalTime(), item.DirectionText, item.Description, marker);
                if (item.Data.Length > 0)
                {
                    writer.WriteLine("  HEX   " + payload.Hex);
                    writer.WriteLine("  ASCII " + payload.Ascii);
                }
            }
        }

        public static void SaveHex(string path, IEnumerable<CaptureEvent> events, PrivacyRedactor redactor,
            string port, string captureInterface)
        {
            using var writer = new StreamWriter(path, false, new UTF8Encoding(false));
            WriteHeader(writer, port, captureInterface, "HEX");
            foreach (CaptureEvent item in events)
            {
                RedactedPayload payload = redactor.Redact(item.Data);
                string suffix = payload.WasRedacted ? " ; MASKED" : string.Empty;
                writer.WriteLine("{0:yyyy-MM-dd HH:mm:ss.fff} {1,-4} {2}{3}",
                    item.Timestamp.ToLocalTime(), item.DirectionText,
                    item.Data.Length > 0 ? payload.Hex : "; " + item.Description, suffix);
            }
        }

        private static void WriteHeader(TextWriter writer, string port, string captureInterface, string format)
        {
            writer.WriteLine("RF-Guru-Serial-Monitor " + format + " diagnostic log");
            writer.WriteLine("Exported: " + DateTimeOffset.Now.ToString("yyyy-MM-dd HH:mm:ss.fff zzz"));
            writer.WriteLine("COM port: " + SanitizeMetadata(port));
            writer.WriteLine("Capture interface: " + SanitizeMetadata(captureInterface));
            writer.WriteLine("Privacy: exported payloads are automatically masked; raw PCAP is not stored.");
            writer.WriteLine(new string('-', 78));
        }

        private static string SanitizeMetadata(string value)
        {
            if (string.IsNullOrWhiteSpace(value))
                return "unknown";
            return new string(value.Where(character => character >= 0x20 && character != '\r' && character != '\n').ToArray());
        }
    }
}
