using Microsoft.Win32;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;

namespace RfGuruSerialMonitor
{
    public sealed class ComPortInfo
    {
        public string PortName { get; set; } = string.Empty;
        public string FriendlyName { get; set; } = string.Empty;
        public string PnpInstanceId { get; set; } = string.Empty;
        public int? VendorId { get; set; }
        public int? ProductId { get; set; }
        public string DeviceSerial { get; set; } = string.Empty;

        public override string ToString()
        {
            string label = string.IsNullOrWhiteSpace(FriendlyName) ? PortName : FriendlyName;
            return label.IndexOf(PortName, StringComparison.OrdinalIgnoreCase) >= 0
                ? label : PortName + " — " + label;
        }
    }

    /// <summary>
    /// Reads Windows device-enumeration registry data only. It never opens a COM handle.
    /// </summary>
    public static class ComPortDiscovery
    {
        private static readonly Regex VidPid = new Regex(
            @"VID_([0-9A-F]{4}).*PID_([0-9A-F]{4})", RegexOptions.IgnoreCase | RegexOptions.Compiled);

        public static IReadOnlyList<ComPortInfo> GetPorts()
        {
            var ports = new Dictionary<string, ComPortInfo>(StringComparer.OrdinalIgnoreCase);
            ReadSerialMap(ports);
            foreach (string bus in new[] { "USB", "FTDIBUS", "SERENUM" })
                ReadEnumerationBus(bus, ports);

            return ports.Values
                .OrderBy(item => PortNumber(item.PortName))
                .ThenBy(item => item.PortName, StringComparer.OrdinalIgnoreCase)
                .ToArray();
        }

        private static void ReadSerialMap(IDictionary<string, ComPortInfo> ports)
        {
            using RegistryKey map = Registry.LocalMachine.OpenSubKey(@"HARDWARE\DEVICEMAP\SERIALCOMM");
            if (map == null)
                return;
            foreach (string valueName in map.GetValueNames())
            {
                string port = Convert.ToString(map.GetValue(valueName));
                if (!string.IsNullOrWhiteSpace(port) && !ports.ContainsKey(port))
                    ports[port] = new ComPortInfo { PortName = port, FriendlyName = port };
            }
        }

        private static void ReadEnumerationBus(string bus, IDictionary<string, ComPortInfo> ports)
        {
            using RegistryKey busKey = Registry.LocalMachine.OpenSubKey(@"SYSTEM\CurrentControlSet\Enum\" + bus);
            if (busKey == null)
                return;

            foreach (string device in SafeNames(busKey))
            {
                using RegistryKey deviceKey = busKey.OpenSubKey(device);
                if (deviceKey == null)
                    continue;
                foreach (string instance in SafeNames(deviceKey))
                {
                    using RegistryKey instanceKey = deviceKey.OpenSubKey(instance);
                    using RegistryKey parameters = instanceKey?.OpenSubKey("Device Parameters");
                    string port = Convert.ToString(parameters?.GetValue("PortName"));
                    if (string.IsNullOrWhiteSpace(port))
                        continue;

                    if (!ports.TryGetValue(port, out ComPortInfo info))
                        ports[port] = info = new ComPortInfo { PortName = port };

                    string friendly = Convert.ToString(instanceKey.GetValue("FriendlyName"));
                    if (string.IsNullOrWhiteSpace(friendly))
                        friendly = Convert.ToString(instanceKey.GetValue("DeviceDesc"));
                    info.FriendlyName = StripResourcePrefix(friendly);
                    info.PnpInstanceId = bus + "\\" + device + "\\" + instance;
                    info.DeviceSerial = instance;

                    Match match = VidPid.Match(device);
                    if (match.Success)
                    {
                        info.VendorId = Convert.ToInt32(match.Groups[1].Value, 16);
                        info.ProductId = Convert.ToInt32(match.Groups[2].Value, 16);
                    }
                }
            }
        }

        private static string[] SafeNames(RegistryKey key)
        {
            try { return key.GetSubKeyNames(); }
            catch { return Array.Empty<string>(); }
        }

        private static string StripResourcePrefix(string value)
        {
            if (string.IsNullOrWhiteSpace(value))
                return string.Empty;
            int semicolon = value.LastIndexOf(';');
            return semicolon >= 0 ? value.Substring(semicolon + 1) : value;
        }

        private static int PortNumber(string port)
        {
            Match match = Regex.Match(port ?? string.Empty, @"(\d+)$");
            return match.Success && int.TryParse(match.Groups[1].Value, out int number) ? number : int.MaxValue;
        }
    }
}
