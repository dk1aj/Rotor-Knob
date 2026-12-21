using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Windows.Forms;

namespace RfGuruSerialMonitor
{
    public sealed class MainForm : Form
    {
        private readonly ComboBox portBox = new ComboBox();
        private readonly ComboBox interfaceBox = new ComboBox();
        private readonly TextBox vidBox = new TextBox();
        private readonly TextBox pidBox = new TextBox();
        private readonly Label dependencyLabel = new Label();
        private readonly Label baudLabel = new Label();
        private readonly Label dtrLabel = new Label();
        private readonly Label rtsLabel = new Label();
        private readonly Label statusLabel = new Label();
        private readonly TextBox masksBox = new TextBox();
        private readonly Button startButton = new Button();
        private readonly Button stopButton = new Button();
        private readonly Button saveTextButton = new Button();
        private readonly Button saveHexButton = new Button();
        private readonly DataGridView grid = new DataGridView();
        private readonly List<CaptureEvent> events = new List<CaptureEvent>();
        private readonly TsharkCaptureBackend backend = new TsharkCaptureBackend();
        private DependencyStatus dependencies = new DependencyStatus();

        public MainForm()
        {
            Text = "RF-Guru-Serial-Monitor";
            MinimumSize = new Size(980, 620);
            Size = new Size(1280, 780);
            StartPosition = FormStartPosition.CenterScreen;
            Font = new Font("Segoe UI", 9F);

            BuildLayout();
            ConfigureGrid();
            backend.EventReceived += BackendEventReceived;
            backend.StatusChanged += BackendStatusChanged;
            FormClosing += OnFormClosing;
            Shown += (sender, args) => RefreshEnvironment();
        }

        private void BuildLayout()
        {
            var root = new TableLayoutPanel
            {
                Dock = DockStyle.Fill,
                ColumnCount = 1,
                RowCount = 4,
                Padding = new Padding(10)
            };
            root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            root.RowStyles.Add(new RowStyle(SizeType.Percent, 100F));
            root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            Controls.Add(root);

            var selector = new TableLayoutPanel
            {
                Dock = DockStyle.Top,
                AutoSize = true,
                ColumnCount = 10,
                Padding = new Padding(0, 0, 0, 6)
            };
            for (int index = 0; index < selector.ColumnCount; index++)
                selector.ColumnStyles.Add(index == 1 || index == 3 ? new ColumnStyle(SizeType.Percent, 50F) :
                    new ColumnStyle(SizeType.AutoSize));

            selector.Controls.Add(MakeLabel("COM-Port"), 0, 0);
            portBox.DropDownStyle = ComboBoxStyle.DropDownList;
            portBox.Dock = DockStyle.Fill;
            portBox.SelectedIndexChanged += PortSelected;
            selector.Controls.Add(portBox, 1, 0);
            selector.Controls.Add(MakeLabel("USBPcap"), 2, 0);
            interfaceBox.DropDownStyle = ComboBoxStyle.DropDownList;
            interfaceBox.Dock = DockStyle.Fill;
            selector.Controls.Add(interfaceBox, 3, 0);
            selector.Controls.Add(MakeLabel("VID"), 4, 0);
            vidBox.Width = 58;
            vidBox.MaxLength = 4;
            selector.Controls.Add(vidBox, 5, 0);
            selector.Controls.Add(MakeLabel("PID"), 6, 0);
            pidBox.Width = 58;
            pidBox.MaxLength = 4;
            selector.Controls.Add(pidBox, 7, 0);

            var refresh = new Button { Text = "Aktualisieren", AutoSize = true };
            refresh.Click += (sender, args) => RefreshEnvironment();
            selector.Controls.Add(refresh, 8, 0);
            dependencyLabel.AutoSize = true;
            dependencyLabel.Anchor = AnchorStyles.Left;
            selector.Controls.Add(dependencyLabel, 9, 0);
            root.Controls.Add(selector, 0, 0);

            var commandBar = new FlowLayoutPanel
            {
                Dock = DockStyle.Top,
                AutoSize = true,
                WrapContents = true,
                Padding = new Padding(0, 0, 0, 6)
            };
            startButton.Text = "Start";
            startButton.AutoSize = true;
            startButton.Click += StartCapture;
            stopButton.Text = "Stop";
            stopButton.AutoSize = true;
            stopButton.Enabled = false;
            stopButton.Click += (sender, args) => StopCapture();
            saveTextButton.Text = "TXT speichern";
            saveTextButton.AutoSize = true;
            saveTextButton.Click += (sender, args) => SaveLog(false);
            saveHexButton.Text = "HEX speichern";
            saveHexButton.AutoSize = true;
            saveHexButton.Click += (sender, args) => SaveLog(true);
            var clearButton = new Button { Text = "Anzeige leeren", AutoSize = true };
            clearButton.Click += (sender, args) => ClearEvents();

            baudLabel.Text = "Baudrate: unbekannt";
            dtrLabel.Text = "DTR: unbekannt";
            rtsLabel.Text = "RTS: unbekannt";
            foreach (Label label in new[] { baudLabel, dtrLabel, rtsLabel })
            {
                label.AutoSize = true;
                label.Margin = new Padding(16, 8, 3, 3);
            }

            commandBar.Controls.AddRange(new Control[]
            {
                startButton, stopButton, saveTextButton, saveHexButton, clearButton,
                baudLabel, dtrLabel, rtsLabel
            });
            root.Controls.Add(commandBar, 0, 1);

            grid.Dock = DockStyle.Fill;
            root.Controls.Add(grid, 0, 2);

            var footer = new TableLayoutPanel
            {
                Dock = DockStyle.Bottom,
                AutoSize = true,
                ColumnCount = 2,
                Padding = new Padding(0, 6, 0, 0)
            };
            footer.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
            footer.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100F));
            footer.Controls.Add(MakeLabel("Zusätzliche Maskierwerte (einer pro Zeile)"), 0, 0);
            masksBox.Multiline = true;
            masksBox.ScrollBars = ScrollBars.Vertical;
            masksBox.Height = 48;
            masksBox.Dock = DockStyle.Fill;
            footer.Controls.Add(masksBox, 1, 0);
            statusLabel.Text = "Bereit. Der COM-Port wird nicht geöffnet.";
            statusLabel.AutoEllipsis = true;
            statusLabel.Dock = DockStyle.Fill;
            statusLabel.ForeColor = Color.FromArgb(45, 70, 100);
            footer.Controls.Add(statusLabel, 0, 1);
            footer.SetColumnSpan(statusLabel, 2);
            root.Controls.Add(footer, 0, 3);
        }

        private static Label MakeLabel(string text) => new Label
        {
            Text = text,
            AutoSize = true,
            Anchor = AnchorStyles.Left,
            Margin = new Padding(3, 7, 6, 3)
        };

        private void ConfigureGrid()
        {
            grid.AllowUserToAddRows = false;
            grid.AllowUserToDeleteRows = false;
            grid.AllowUserToOrderColumns = true;
            grid.ReadOnly = true;
            grid.RowHeadersVisible = false;
            grid.SelectionMode = DataGridViewSelectionMode.FullRowSelect;
            grid.AutoSizeRowsMode = DataGridViewAutoSizeRowsMode.None;
            grid.BackgroundColor = SystemColors.Window;
            grid.Columns.Add("Time", "Zeit");
            grid.Columns.Add("Direction", "Richtung");
            grid.Columns.Add("Length", "Länge");
            grid.Columns.Add("Hex", "HEX");
            grid.Columns.Add("Ascii", "ASCII");
            grid.Columns.Add("Description", "Ereignis");
            grid.Columns[0].Width = 105;
            grid.Columns[1].Width = 68;
            grid.Columns[2].Width = 58;
            grid.Columns[3].Width = 390;
            grid.Columns[4].Width = 250;
            grid.Columns[5].AutoSizeMode = DataGridViewAutoSizeColumnMode.Fill;
            grid.DefaultCellStyle.Font = new Font("Consolas", 9F);
        }

        private void RefreshEnvironment()
        {
            if (backend.IsRunning)
                return;
            Cursor = Cursors.WaitCursor;
            try
            {
                string selectedPort = (portBox.SelectedItem as ComPortInfo)?.PortName;
                portBox.Items.Clear();
                foreach (ComPortInfo port in ComPortDiscovery.GetPorts())
                    portBox.Items.Add(port);
                SelectPort(selectedPort);

                dependencies = TsharkCaptureBackend.InspectDependencies();
                interfaceBox.Items.Clear();
                foreach (string item in dependencies.UsbPcapInterfaces)
                    interfaceBox.Items.Add(item);
                if (interfaceBox.Items.Count > 0)
                    interfaceBox.SelectedIndex = 0;

                if (dependencies.Ready)
                {
                    dependencyLabel.Text = "USBPcap/TShark bereit";
                    dependencyLabel.ForeColor = Color.DarkGreen;
                    statusLabel.Text = dependencies.Version;
                }
                else
                {
                    dependencyLabel.Text = "USBPcap/TShark fehlt";
                    dependencyLabel.ForeColor = Color.DarkRed;
                    statusLabel.Text = DependencyProblem();
                }
                UpdateButtons();
            }
            finally
            {
                Cursor = Cursors.Default;
            }
        }

        private string DependencyProblem()
        {
            if (string.IsNullOrWhiteSpace(dependencies.TsharkPath))
                return "TShark ist nicht installiert. Siehe README: Wireshark 4.4+ mit USBPcap installieren.";
            if (dependencies.UsbPcapInterfaces.Count == 0)
                return "TShark wurde gefunden, aber keine USBPcap-Schnittstelle. USBPcap installieren und Windows neu starten.";
            return "TShark fehlen benötigte USB-Felder: " + string.Join(", ", dependencies.MissingFields);
        }

        private void SelectPort(string desired)
        {
            if (portBox.Items.Count == 0)
                return;
            int index = 0;
            if (!string.IsNullOrWhiteSpace(desired))
            {
                for (int item = 0; item < portBox.Items.Count; item++)
                {
                    if (string.Equals(((ComPortInfo)portBox.Items[item]).PortName, desired,
                        StringComparison.OrdinalIgnoreCase))
                    {
                        index = item;
                        break;
                    }
                }
            }
            portBox.SelectedIndex = index;
        }

        private void PortSelected(object sender, EventArgs args)
        {
            if (portBox.SelectedItem is ComPortInfo port)
            {
                vidBox.Text = port.VendorId.HasValue ? port.VendorId.Value.ToString("X4") : string.Empty;
                pidBox.Text = port.ProductId.HasValue ? port.ProductId.Value.ToString("X4") : string.Empty;
                if (!string.IsNullOrWhiteSpace(port.DeviceSerial) && masksBox.TextLength == 0)
                    masksBox.Text = port.DeviceSerial;
            }
            UpdateButtons();
        }

        private void StartCapture(object sender, EventArgs args)
        {
            if (!(portBox.SelectedItem is ComPortInfo port))
            {
                MessageBox.Show(this, "Bitte einen COM-Port auswählen.", Text,
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            if (!dependencies.Ready)
            {
                MessageBox.Show(this, DependencyProblem(), Text,
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            if (!TryHex16(vidBox.Text, out int vid) || !TryHex16(pidBox.Text, out int pid))
            {
                MessageBox.Show(this, "VID und PID müssen vierstellige Hexwerte sein.", Text,
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            try
            {
                backend.Start(dependencies.TsharkPath, new CaptureFilter
                {
                    Interface = Convert.ToString(interfaceBox.SelectedItem),
                    VendorId = vid,
                    ProductId = pid
                });
                AddEvent(new CaptureEvent
                {
                    Timestamp = DateTimeOffset.Now,
                    Direction = CaptureDirection.Info,
                    Description = "Passiver Mitschnitt für " + port.PortName +
                        " (VID=" + vid.ToString("X4") + ", PID=" + pid.ToString("X4") + ") gestartet"
                });
                portBox.Enabled = interfaceBox.Enabled = vidBox.Enabled = pidBox.Enabled = false;
                startButton.Enabled = false;
                stopButton.Enabled = true;
            }
            catch (Exception exception)
            {
                MessageBox.Show(this, exception.Message, Text, MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private void StopCapture()
        {
            backend.Stop();
            portBox.Enabled = interfaceBox.Enabled = vidBox.Enabled = pidBox.Enabled = true;
            UpdateButtons();
        }

        private void BackendEventReceived(CaptureEvent item)
        {
            if (IsDisposed)
                return;
            BeginInvoke(new Action(() => AddEvent(item)));
        }

        private void BackendStatusChanged(string text)
        {
            if (IsDisposed)
                return;
            BeginInvoke(new Action(() =>
            {
                statusLabel.Text = text;
                if (!backend.IsRunning)
                {
                    backend.Stop();
                    portBox.Enabled = interfaceBox.Enabled = vidBox.Enabled = pidBox.Enabled = true;
                    UpdateButtons();
                }
            }));
        }

        private void AddEvent(CaptureEvent item)
        {
            events.Add(item);
            grid.Rows.Add(item.TimestampText, item.DirectionText,
                item.Data.Length == 0 ? string.Empty : item.Data.Length.ToString(),
                item.HexText, item.AsciiText, item.Description);
            DataGridViewRow row = grid.Rows[grid.Rows.Count - 1];
            if (item.Direction == CaptureDirection.Tx)
                row.DefaultCellStyle.ForeColor = Color.DarkBlue;
            else if (item.Direction == CaptureDirection.Rx)
                row.DefaultCellStyle.ForeColor = Color.DarkGreen;
            else if (item.Direction == CaptureDirection.Control)
                row.DefaultCellStyle.ForeColor = Color.DarkOrange;

            if (item.BaudRate.HasValue)
                baudLabel.Text = "Baudrate: " + item.BaudRate.Value;
            if (item.Dtr.HasValue)
                dtrLabel.Text = "DTR: " + (item.Dtr.Value ? "ON" : "OFF");
            if (item.Rts.HasValue)
                rtsLabel.Text = "RTS: " + (item.Rts.Value ? "ON" : "OFF");
            if (grid.Rows.Count > 0)
                grid.FirstDisplayedScrollingRowIndex = grid.Rows.Count - 1;
            saveTextButton.Enabled = saveHexButton.Enabled = events.Count > 0;
        }

        private void ClearEvents()
        {
            if (backend.IsRunning && MessageBox.Show(this,
                "Die laufende Aufzeichnung wird nicht gestoppt. Anzeige trotzdem leeren?", Text,
                MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes)
                return;
            events.Clear();
            grid.Rows.Clear();
            baudLabel.Text = "Baudrate: unbekannt";
            dtrLabel.Text = "DTR: unbekannt";
            rtsLabel.Text = "RTS: unbekannt";
            UpdateButtons();
        }

        private void SaveLog(bool hex)
        {
            if (events.Count == 0)
                return;
            using var dialog = new SaveFileDialog
            {
                Title = hex ? "Maskiertes HEX-Protokoll speichern" : "Maskiertes TXT-Protokoll speichern",
                Filter = hex ? "HEX-Protokoll (*.hex)|*.hex|Alle Dateien (*.*)|*.*" :
                    "Textprotokoll (*.txt)|*.txt|Alle Dateien (*.*)|*.*",
                DefaultExt = hex ? "hex" : "txt",
                AddExtension = true,
                FileName = "RF-Guru-Serial-" + DateTime.Now.ToString("yyyyMMdd-HHmmss")
            };
            if (dialog.ShowDialog(this) != DialogResult.OK)
                return;

            try
            {
                PrivacyRedactor redactor = CreateRedactor();
                string port = (portBox.SelectedItem as ComPortInfo)?.PortName ?? "unknown";
                string captureInterface = Convert.ToString(interfaceBox.SelectedItem);
                if (hex)
                    LogExporter.SaveHex(dialog.FileName, events.ToArray(), redactor, port, captureInterface);
                else
                    LogExporter.SaveText(dialog.FileName, events.ToArray(), redactor, port, captureInterface);
                statusLabel.Text = "Maskiertes Protokoll gespeichert: " + dialog.FileName;
            }
            catch (Exception exception)
            {
                MessageBox.Show(this, exception.Message, Text, MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private PrivacyRedactor CreateRedactor()
        {
            var values = masksBox.Lines.Where(line => !string.IsNullOrWhiteSpace(line)).ToList();
            if (portBox.SelectedItem is ComPortInfo port && !string.IsNullOrWhiteSpace(port.DeviceSerial))
                values.Add(port.DeviceSerial);
            return new PrivacyRedactor(values);
        }

        private void UpdateButtons()
        {
            startButton.Enabled = !backend.IsRunning && dependencies.Ready &&
                portBox.SelectedItem != null && interfaceBox.SelectedItem != null;
            stopButton.Enabled = backend.IsRunning;
            saveTextButton.Enabled = saveHexButton.Enabled = events.Count > 0;
        }

        private static bool TryHex16(string text, out int value)
        {
            return int.TryParse(text, System.Globalization.NumberStyles.HexNumber,
                System.Globalization.CultureInfo.InvariantCulture, out value) && value >= 0 && value <= 0xffff;
        }

        private void OnFormClosing(object sender, FormClosingEventArgs args)
        {
            backend.Dispose();
        }
    }
}
