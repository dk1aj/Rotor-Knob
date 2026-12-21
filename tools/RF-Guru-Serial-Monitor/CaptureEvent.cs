using System;
using System.Linq;
using System.Text;

namespace RfGuruSerialMonitor
{
    public enum CaptureDirection
    {
        Tx,
        Rx,
        Control,
        Info
    }

    public sealed class CaptureEvent
    {
        public DateTimeOffset Timestamp { get; set; }
        public CaptureDirection Direction { get; set; }
        public byte[] Data { get; set; } = Array.Empty<byte>();
        public string Description { get; set; } = string.Empty;
        public int? BaudRate { get; set; }
        public bool? Dtr { get; set; }
        public bool? Rts { get; set; }

        public string TimestampText => Timestamp.ToLocalTime().ToString("HH:mm:ss.fff");
        public string DirectionText => Direction == CaptureDirection.Tx ? "TX" :
            Direction == CaptureDirection.Rx ? "RX" :
            Direction == CaptureDirection.Control ? "CTRL" : "INFO";
        public string HexText => string.Join(" ", Data.Select(value => value.ToString("X2")));
        public string AsciiText => Encoding.ASCII.GetString(Data.Select(value =>
            value >= 0x20 && value <= 0x7e ? value : (byte)'.').ToArray());
    }
}
