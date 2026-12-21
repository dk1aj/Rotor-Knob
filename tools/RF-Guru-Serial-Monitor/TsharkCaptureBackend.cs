using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;

namespace RfGuruSerialMonitor
{
    public sealed class DependencyStatus
    {
        public string TsharkPath { get; set; } = string.Empty;
        public string Version { get; set; } = string.Empty;
        public IReadOnlyList<string> UsbPcapInterfaces { get; set; } = Array.Empty<string>();
        public IReadOnlyList<string> MissingFields { get; set; } = Array.Empty<string>();
        public bool Ready => File.Exists(TsharkPath) && UsbPcapInterfaces.Count > 0 && MissingFields.Count == 0;
    }

    public sealed class CaptureFilter
    {
        public int VendorId { get; set; }
        public int ProductId { get; set; }
        public string Interface { get; set; } = string.Empty;
    }

    public sealed class TsharkCaptureBackend : IDisposable
    {
        private static readonly string[] RequiredFields =
        {
            "frame.time_epoch",
            "usb.device_address",
            "usb.endpoint_address",
            "usbcom.data.out_payload",
            "usbcom.data.in_payload",
            "usbcom.control.request_code",
            "usbcom.control.value",
            "usbcom.control.payload",
            "usb.capdata"
        };

        private readonly TsharkLineParser parser = new TsharkLineParser();
        private Process process;

        public event Action<CaptureEvent> EventReceived;
        public event Action<string> StatusChanged;
        public bool IsRunning => process != null && !process.HasExited;

        public static DependencyStatus InspectDependencies()
        {
            string path = FindTshark();
            if (string.IsNullOrWhiteSpace(path))
                return new DependencyStatus { MissingFields = RequiredFields };

            string version = RunAndRead(path, "--version", 5000).Split('\n').FirstOrDefault()?.Trim() ?? string.Empty;
            string fields = RunAndRead(path, "-G fields", 15000);
            string interfaces = RunAndRead(path, "-D", 10000);

            var missing = RequiredFields.Where(field =>
                fields.IndexOf("\t" + field + "\t", StringComparison.Ordinal) < 0 &&
                fields.IndexOf("\t" + field + "\r", StringComparison.Ordinal) < 0 &&
                fields.IndexOf("\t" + field + "\n", StringComparison.Ordinal) < 0).ToArray();

            var usb = new List<string>();
            foreach (string line in interfaces.Split(new[] { '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries))
            {
                Match match = Regex.Match(line, @"\b(USBPcap\d+)\b", RegexOptions.IgnoreCase);
                if (match.Success && !usb.Contains(match.Groups[1].Value, StringComparer.OrdinalIgnoreCase))
                    usb.Add(match.Groups[1].Value);
            }

            return new DependencyStatus
            {
                TsharkPath = path,
                Version = version,
                UsbPcapInterfaces = usb,
                MissingFields = missing
            };
        }

        public void Start(string tsharkPath, CaptureFilter filter)
        {
            if (IsRunning)
                throw new InvalidOperationException("A capture is already running.");
            if (!File.Exists(tsharkPath))
                throw new FileNotFoundException("tshark.exe was not found.", tsharkPath);
            if (string.IsNullOrWhiteSpace(filter.Interface) || !Regex.IsMatch(filter.Interface, @"^USBPcap\d+$"))
                throw new ArgumentException("Invalid USBPcap interface.", nameof(filter));
            if (filter.VendorId < 0 || filter.VendorId > 0xffff || filter.ProductId < 0 || filter.ProductId > 0xffff)
                throw new ArgumentOutOfRangeException(nameof(filter), "VID and PID must be 16-bit values.");

            string displayFilter = string.Format(
                "(usb.idVendor == 0x{0:x4} && usb.idProduct == 0x{1:x4}) && " +
                "(usbcom.data.out_payload || usbcom.data.in_payload || usbcom.control.request_code)",
                filter.VendorId, filter.ProductId);

            var args = new StringBuilder();
            args.Append("-l -n -i ").Append(Quote(filter.Interface));
            args.Append(" -Y ").Append(Quote(displayFilter));
            args.Append(" -T fields -E separator=/t -E quote=n -E occurrence=f");
            foreach (string field in RequiredFields)
                args.Append(" -e ").Append(field);

            var startInfo = new ProcessStartInfo
            {
                FileName = tsharkPath,
                Arguments = args.ToString(),
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                CreateNoWindow = true,
                StandardOutputEncoding = Encoding.UTF8,
                StandardErrorEncoding = Encoding.UTF8
            };

            process = new Process { StartInfo = startInfo, EnableRaisingEvents = true };
            process.OutputDataReceived += OnOutput;
            process.ErrorDataReceived += OnError;
            process.Exited += OnExited;
            if (!process.Start())
                throw new InvalidOperationException("TShark could not be started.");
            process.BeginOutputReadLine();
            process.BeginErrorReadLine();
            RaiseStatus("Passive capture started on " + filter.Interface + ".");
        }

        public void Stop()
        {
            Process current = process;
            if (current == null)
                return;
            try
            {
                if (!current.HasExited)
                {
                    current.Kill();
                    current.WaitForExit(3000);
                }
            }
            catch (InvalidOperationException) { }
            finally
            {
                current.OutputDataReceived -= OnOutput;
                current.ErrorDataReceived -= OnError;
                current.Exited -= OnExited;
                current.Dispose();
                if (ReferenceEquals(process, current))
                    process = null;
                RaiseStatus("Capture stopped.");
            }
        }

        public void Dispose() => Stop();

        private void OnOutput(object sender, DataReceivedEventArgs args)
        {
            if (string.IsNullOrWhiteSpace(args.Data))
                return;
            foreach (CaptureEvent item in parser.Parse(args.Data))
                EventReceived?.Invoke(item);
        }

        private void OnError(object sender, DataReceivedEventArgs args)
        {
            if (!string.IsNullOrWhiteSpace(args.Data))
                RaiseStatus("TShark: " + args.Data.Trim());
        }

        private void OnExited(object sender, EventArgs args)
        {
            Process current = sender as Process;
            string text = current == null ? "Capture process ended." :
                "Capture process ended (exit code " + current.ExitCode + ").";
            RaiseStatus(text);
        }

        private void RaiseStatus(string text) => StatusChanged?.Invoke(text);

        private static string FindTshark()
        {
            string fromPath = FindOnPath("tshark.exe");
            if (!string.IsNullOrWhiteSpace(fromPath))
                return fromPath;

            foreach (string root in new[]
            {
                Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles),
                Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86)
            })
            {
                string candidate = Path.Combine(root ?? string.Empty, "Wireshark", "tshark.exe");
                if (File.Exists(candidate))
                    return candidate;
            }
            return string.Empty;
        }

        private static string FindOnPath(string fileName)
        {
            foreach (string directory in (Environment.GetEnvironmentVariable("PATH") ?? string.Empty)
                .Split(Path.PathSeparator))
            {
                try
                {
                    string candidate = Path.Combine(directory.Trim(), fileName);
                    if (File.Exists(candidate))
                        return candidate;
                }
                catch (ArgumentException) { }
            }
            return string.Empty;
        }

        private static string RunAndRead(string file, string arguments, int timeoutMilliseconds)
        {
            try
            {
                using var command = new Process
                {
                    StartInfo = new ProcessStartInfo
                    {
                        FileName = file,
                        Arguments = arguments,
                        UseShellExecute = false,
                        RedirectStandardOutput = true,
                        RedirectStandardError = true,
                        CreateNoWindow = true
                    }
                };
                command.Start();
                string output = command.StandardOutput.ReadToEnd();
                string error = command.StandardError.ReadToEnd();
                if (!command.WaitForExit(timeoutMilliseconds))
                {
                    command.Kill();
                    return output + "\n" + error;
                }
                return output + "\n" + error;
            }
            catch
            {
                return string.Empty;
            }
        }

        private static string Quote(string value) => "\"" + (value ?? string.Empty).Replace("\"", "\\\"") + "\"";
    }
}
