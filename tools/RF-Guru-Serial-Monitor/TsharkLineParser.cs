using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;

namespace RfGuruSerialMonitor
{
    /// <summary>
    /// Parses the fixed TSV field order emitted by TsharkCaptureBackend.
    /// The parser has no device I/O and is intentionally testable from fixtures.
    /// </summary>
    public sealed class TsharkLineParser
    {
        public const int FieldCount = 9;

        public IReadOnlyList<CaptureEvent> Parse(string line)
        {
            var result = new List<CaptureEvent>();
            if (string.IsNullOrWhiteSpace(line))
                return result;

            string[] fields = line.Split('\t');
            if (fields.Length < FieldCount)
                Array.Resize(ref fields, FieldCount);

            DateTimeOffset timestamp = ParseTimestamp(fields[0]);
            byte[] tx = ParseHex(fields[3]);
            byte[] rx = ParseHex(fields[4]);
            int? request = ParseInteger(fields[5]);
            int? value = ParseInteger(fields[6]);
            byte[] controlPayload = ParseHex(fields[7]);
            byte[] fallbackPayload = ParseHex(fields[8]);

            if (tx.Length > 0)
                result.Add(DataEvent(timestamp, CaptureDirection.Tx, tx));
            if (rx.Length > 0)
                result.Add(DataEvent(timestamp, CaptureDirection.Rx, rx));

            if (request == 0x20)
            {
                byte[] payload = controlPayload.Length > 0 ? controlPayload : fallbackPayload;
                if (payload.Length >= 4)
                {
                    int baud = payload[0] | payload[1] << 8 | payload[2] << 16 | payload[3] << 24;
                    result.Add(new CaptureEvent
                    {
                        Timestamp = timestamp,
                        Direction = CaptureDirection.Control,
                        Data = payload,
                        BaudRate = baud,
                        Description = "SET_LINE_CODING: Baudrate " + baud.ToString(CultureInfo.InvariantCulture)
                    });
                }
            }
            else if (request == 0x22 && value.HasValue)
            {
                bool dtr = (value.Value & 0x01) != 0;
                bool rts = (value.Value & 0x02) != 0;
                result.Add(new CaptureEvent
                {
                    Timestamp = timestamp,
                    Direction = CaptureDirection.Control,
                    Dtr = dtr,
                    Rts = rts,
                    Description = "SET_CONTROL_LINE_STATE: DTR=" + OnOff(dtr) + " RTS=" + OnOff(rts)
                });
            }

            return result;
        }

        private static CaptureEvent DataEvent(DateTimeOffset timestamp, CaptureDirection direction, byte[] data)
        {
            return new CaptureEvent
            {
                Timestamp = timestamp,
                Direction = direction,
                Data = data,
                Description = data.Length.ToString(CultureInfo.InvariantCulture) + " Byte"
            };
        }

        public static byte[] ParseHex(string text)
        {
            if (string.IsNullOrWhiteSpace(text))
                return Array.Empty<byte>();

            string compact = new string(text.Where(Uri.IsHexDigit).ToArray());
            if (compact.Length < 2)
                return Array.Empty<byte>();
            if ((compact.Length & 1) != 0)
                compact = compact.Substring(0, compact.Length - 1);

            var bytes = new byte[compact.Length / 2];
            for (int index = 0; index < bytes.Length; index++)
            {
                if (!byte.TryParse(compact.Substring(index * 2, 2), NumberStyles.HexNumber,
                    CultureInfo.InvariantCulture, out bytes[index]))
                    return Array.Empty<byte>();
            }
            return bytes;
        }

        private static int? ParseInteger(string text)
        {
            if (string.IsNullOrWhiteSpace(text))
                return null;
            text = text.Trim();
            if (text.StartsWith("0x", StringComparison.OrdinalIgnoreCase) &&
                int.TryParse(text.Substring(2), NumberStyles.HexNumber, CultureInfo.InvariantCulture, out int hex))
                return hex;
            if (int.TryParse(text, NumberStyles.Integer, CultureInfo.InvariantCulture, out int dec))
                return dec;
            return null;
        }

        private static DateTimeOffset ParseTimestamp(string text)
        {
            if (decimal.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out decimal seconds))
            {
                long milliseconds = decimal.ToInt64(decimal.Round(seconds * 1000m, 0, MidpointRounding.AwayFromZero));
                try { return DateTimeOffset.FromUnixTimeMilliseconds(milliseconds); }
                catch (ArgumentOutOfRangeException) { }
            }
            return DateTimeOffset.Now;
        }

        private static string OnOff(bool value) => value ? "ON" : "OFF";
    }
}
