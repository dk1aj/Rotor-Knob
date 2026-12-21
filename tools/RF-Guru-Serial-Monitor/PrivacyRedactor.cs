using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;

namespace RfGuruSerialMonitor
{
    public sealed class RedactedPayload
    {
        public string Hex { get; set; } = string.Empty;
        public string Ascii { get; set; } = string.Empty;
        public bool WasRedacted { get; set; }
    }

    /// <summary>
    /// Export-only redaction. The live view remains useful for diagnosis, while
    /// exported logs never receive the original payload directly.
    /// </summary>
    public sealed class PrivacyRedactor
    {
        private static readonly Regex[] SensitivePatterns =
        {
            new Regex(@"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", RegexOptions.Compiled),
            new Regex(@"(?i)\b(?:[0-9A-F]{2}[:-]){5}[0-9A-F]{2}\b", RegexOptions.Compiled),
            new Regex(@"(?i)\b[0-9A-F]{8}-[0-9A-F]{4}-[1-5][0-9A-F]{3}-[89AB][0-9A-F]{3}-[0-9A-F]{12}\b", RegexOptions.Compiled),
            new Regex(@"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b", RegexOptions.Compiled),
            new Regex(@"(?i)\bBearer\s+[A-Z0-9._~+\-/]+=*", RegexOptions.Compiled),
            new Regex(@"(?i)\b(?:authorization|auth|token|secret|password|passwd|cookie|serial|device[_-]?id|mac|signature|nonce)\s*[:=]\s*[^\s,;]+", RegexOptions.Compiled),
            new Regex(@"\b(?:[A-Fa-f0-9]{24,}|[A-Za-z0-9+/_-]{24,}={0,2})\b", RegexOptions.Compiled)
        };

        private readonly List<byte[]> exactValues = new List<byte[]>();

        public PrivacyRedactor(IEnumerable<string> customValues)
        {
            foreach (string value in customValues ?? Enumerable.Empty<string>())
                AddExactValue(value);
        }

        public RedactedPayload Redact(byte[] source)
        {
            source = source ?? Array.Empty<byte>();
            var masked = new bool[source.Length];
            string latin = Encoding.GetEncoding(28591).GetString(source);

            foreach (Regex pattern in SensitivePatterns)
            {
                foreach (Match match in pattern.Matches(latin))
                    Mark(masked, match.Index, match.Length);
            }

            foreach (byte[] exact in exactValues)
                MarkOccurrences(source, exact, masked);

            var hex = new StringBuilder(source.Length * 3);
            var ascii = new StringBuilder(source.Length);
            for (int index = 0; index < source.Length; index++)
            {
                if (index > 0)
                    hex.Append(' ');
                if (masked[index])
                {
                    hex.Append("XX");
                    ascii.Append('*');
                }
                else
                {
                    hex.Append(source[index].ToString("X2"));
                    ascii.Append(source[index] >= 0x20 && source[index] <= 0x7e ? (char)source[index] : '.');
                }
            }

            return new RedactedPayload
            {
                Hex = hex.ToString(),
                Ascii = ascii.ToString(),
                WasRedacted = masked.Any(value => value)
            };
        }

        private void AddExactValue(string value)
        {
            if (string.IsNullOrWhiteSpace(value))
                return;
            value = value.Trim();
            byte[] text = Encoding.UTF8.GetBytes(value);
            if (text.Length >= 3)
                exactValues.Add(text);

            string hex = Regex.Replace(value, "[^0-9A-Fa-f]", string.Empty);
            if (hex.Length >= 6 && (hex.Length & 1) == 0)
            {
                byte[] bytes = TsharkLineParser.ParseHex(hex);
                if (bytes.Length >= 3)
                    exactValues.Add(bytes);
            }
        }

        private static void Mark(bool[] mask, int start, int length)
        {
            int end = Math.Min(mask.Length, start + length);
            for (int index = Math.Max(0, start); index < end; index++)
                mask[index] = true;
        }

        private static void MarkOccurrences(byte[] source, byte[] needle, bool[] mask)
        {
            if (needle.Length == 0 || source.Length < needle.Length)
                return;
            for (int offset = 0; offset <= source.Length - needle.Length; offset++)
            {
                bool equal = true;
                for (int index = 0; index < needle.Length; index++)
                {
                    if (source[offset + index] != needle[index])
                    {
                        equal = false;
                        break;
                    }
                }
                if (equal)
                    Mark(mask, offset, needle.Length);
            }
        }
    }
}
