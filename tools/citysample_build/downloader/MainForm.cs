using System.Diagnostics;
using System.Net;
using System.Net.Http.Headers;
using System.Security.Cryptography;

namespace CitySampleDownloader;

internal sealed class MainForm : Form
{
    private readonly TextBox _downloadDir = new();
    private readonly TextBox _installDir = new();
    private readonly CheckBox _launch = new();
    private readonly CheckBox _cleanup = new();
    private readonly ProgressBar _progress = new();
    private readonly Label _status = new();
    private readonly Label _detail = new();
    private readonly Button _install = new();
    private readonly Button _cancel = new();

    private readonly HttpClient _http = new() { Timeout = Timeout.InfiniteTimeSpan };
    private readonly Stopwatch _clock = new();
    private readonly bool _auto;
    private CancellationTokenSource? _cts;
    private long _lastBytes;
    private TimeSpan _lastSample;

    public MainForm(StartOptions options)
    {
        _auto = options.Auto;
        Text = "City Sample Installer";
        ClientSize = new Size(640, 400);
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        Font = new Font("Segoe UI", 9F);

        var title = new Label
        {
            Text = "City Sample",
            Font = new Font("Segoe UI Semibold", 18F),
            AutoSize = true,
            Location = new Point(22, 14)
        };
        var subtitle = new Label
        {
            Text = "Full City Sample for Windows  -  one-click installer",
            ForeColor = SystemColors.GrayText,
            AutoSize = true,
            Location = new Point(25, 50)
        };
        var info = new Label
        {
            Text = $"Downloads about {Assets.TotalBytes / 1073741824.0:F1} GiB and installs the complete Big City build. " +
                   "Downloaded parts are verified with SHA-256 before installing.",
            Location = new Point(24, 82),
            Size = new Size(592, 36)
        };

        var downloadLabel = new Label { Text = "Download folder", AutoSize = true, Location = new Point(24, 122) };
        _downloadDir.Location = new Point(24, 142);
        _downloadDir.Size = new Size(470, 23);
        _downloadDir.ReadOnly = true;
        _downloadDir.Text = DefaultDownloadDir();
        var browseDownload = new Button { Text = "Change...", Location = new Point(504, 140), Size = new Size(112, 26) };
        browseDownload.Click += (_, _) => BrowseInto(_downloadDir);

        var installLabel = new Label { Text = "Install folder", AutoSize = true, Location = new Point(24, 174) };
        _installDir.Location = new Point(24, 194);
        _installDir.Size = new Size(470, 23);
        _installDir.PlaceholderText = @"Default: %LOCALAPPDATA%\Programs\CitySample";
        var browseInstall = new Button { Text = "Browse...", Location = new Point(504, 192), Size = new Size(112, 26) };
        browseInstall.Click += (_, _) => BrowseInto(_installDir);

        _launch.Text = "Launch City Sample when the install finishes";
        _launch.Location = new Point(24, 228);
        _launch.AutoSize = true;
        _launch.Checked = true;

        _cleanup.Text = $"Delete the {Assets.TotalBytes / 1073741824.0:F1} GiB of downloaded parts after installing";
        _cleanup.Location = new Point(24, 250);
        _cleanup.AutoSize = true;
        _cleanup.Checked = true;

        _progress.Location = new Point(24, 284);
        _progress.Size = new Size(592, 18);
        _progress.Minimum = 0;
        _progress.Maximum = 1000;

        _status.Location = new Point(24, 308);
        _status.Size = new Size(592, 20);
        _status.Text = "Ready.";

        _detail.Location = new Point(24, 328);
        _detail.Size = new Size(592, 20);
        _detail.ForeColor = SystemColors.GrayText;

        _install.Text = "Install";
        _install.Location = new Point(400, 356);
        _install.Size = new Size(104, 32);
        _install.Click += InstallOnClick;

        _cancel.Text = "Cancel";
        _cancel.Location = new Point(512, 356);
        _cancel.Size = new Size(104, 32);
        _cancel.Enabled = false;
        _cancel.Click += (_, _) => _cts?.Cancel();

        Controls.AddRange(new Control[]
        {
            title, subtitle, info,
            downloadLabel, _downloadDir, browseDownload,
            installLabel, _installDir, browseInstall,
            _launch, _cleanup,
            _progress, _status, _detail,
            _install, _cancel
        });

        if (!string.IsNullOrWhiteSpace(options.DownloadDir))
        {
            _downloadDir.Text = options.DownloadDir;
        }
        if (!string.IsNullOrWhiteSpace(options.InstallDir))
        {
            _installDir.Text = options.InstallDir;
        }

        if (_auto)
        {
            _launch.Checked = false;
            _cleanup.Checked = false;
            Shown += (_, _) => InstallOnClick(null, EventArgs.Empty);
        }
    }

    private static string DefaultDownloadDir()
        => Path.Combine(Path.GetTempPath(), "CitySampleSetup");

    private static void BrowseInto(TextBox target)
    {
        string start = Directory.Exists(target.Text)
            ? target.Text
            : Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
        using var dialog = new FolderBrowserDialog { SelectedPath = start };
        if (dialog.ShowDialog() == DialogResult.OK)
        {
            target.Text = dialog.SelectedPath;
        }
    }

    private async void InstallOnClick(object? sender, EventArgs e)
    {
        _install.Enabled = false;
        _cancel.Enabled = true;
        _cts = new CancellationTokenSource();
        _clock.Restart();
        _lastBytes = 0;
        _lastSample = TimeSpan.Zero;
        _progress.Value = 0;

        var downloadDir = _downloadDir.Text;
        var installDir = _installDir.Text.Trim();
        try
        {
            Directory.CreateDirectory(downloadDir);
            WarnAboutSpace(downloadDir, installDir, _auto);

            long done = 0;
            foreach (var file in Assets.Files)
            {
                var finalPath = Path.Combine(downloadDir, file.Name);
                var partPath = finalPath + ".part";

                if (File.Exists(finalPath))
                {
                    _status.Text = $"Verifying existing {file.Name}...";
                    if (await HashesMatch(finalPath, file, _cts.Token))
                    {
                        done += file.Size;
                        Report(done);
                        continue;
                    }
                    File.Delete(finalPath);
                }

                bool verified = false;
                for (int attempt = 1; attempt <= 3 && !verified; attempt++)
                {
                    if (attempt > 1)
                    {
                        _status.Text = $"Retrying {file.Name} (attempt {attempt})...";
                        TryDelete(partPath);
                    }

                    await Download(file, partPath, done, _cts.Token);
                    _status.Text = $"Verifying {file.Name}...";
                    verified = await HashesMatch(partPath, file, _cts.Token);
                    if (!verified)
                    {
                        TryDelete(partPath);
                    }
                }

                if (!verified)
                {
                    throw new InvalidDataException($"{file.Name} failed verification after three attempts.");
                }

                File.Move(partPath, finalPath, overwrite: true);
                done += file.Size;
                Report(done);
            }

            _cancel.Enabled = false;
            _status.Text = "Installing...";
            _detail.Text = "Unpacking the city. This takes a few minutes.";
            _progress.Value = 1000;

            var setup = Path.Combine(downloadDir, "CitySampleSetup.exe");
            var psi = new ProcessStartInfo(setup)
            {
                UseShellExecute = false,
                WorkingDirectory = downloadDir
            };
            psi.ArgumentList.Add("/SILENT");
            psi.ArgumentList.Add("/SUPPRESSMSGBOXES");
            psi.ArgumentList.Add("/NORESTART");
            if (!string.IsNullOrWhiteSpace(installDir))
            {
                psi.ArgumentList.Add($"/DIR={installDir}");
            }

            using var process = Process.Start(psi) ?? throw new InvalidOperationException("Could not start the installer.");
            await process.WaitForExitAsync();
            if (process.ExitCode != 0)
            {
                throw new InvalidOperationException($"The installer exited with code {process.ExitCode}.");
            }

            _status.Text = "Installed.";
            _detail.Text = "City Sample is ready.";
            if (_cleanup.Checked)
            {
                foreach (var file in Assets.Files)
                {
                    TryDelete(Path.Combine(downloadDir, file.Name));
                    TryDelete(Path.Combine(downloadDir, file.Name) + ".part");
                }
            }

            if (_launch.Checked)
            {
                LaunchGame(installDir);
            }

            if (_auto)
            {
                Environment.ExitCode = 0;
                Close();
                return;
            }

            MessageBox.Show(this, "City Sample has been installed.", "City Sample", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }
        catch (OperationCanceledException)
        {
            if (_auto)
            {
                Environment.ExitCode = 2;
                Close();
                return;
            }
            _status.Text = "Cancelled. Partial downloads are kept for the next run.";
        }
        catch (Exception ex)
        {
            if (_auto)
            {
                try
                {
                    File.WriteAllText(Path.Combine(downloadDir, "auto_error.txt"), ex.ToString());
                }
                catch
                {
                    // Diagnostics are best effort.
                }
                Environment.ExitCode = 1;
                Close();
                return;
            }
            _status.Text = "Failed.";
            MessageBox.Show(this, ex.Message, "City Sample Installer", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
        finally
        {
            _cancel.Enabled = false;
            _install.Enabled = true;
            _install.Text = "Install";
        }
    }

    private async Task Download(Asset file, string partPath, long completed, CancellationToken token)
    {
        long existing = File.Exists(partPath) ? new FileInfo(partPath).Length : 0;
        if (existing > file.Size)
        {
            TryDelete(partPath);
            existing = 0;
        }

        if (existing == file.Size)
        {
            return;
        }

        using var request = new HttpRequestMessage(HttpMethod.Get, Assets.Url(file.Name));
        if (existing > 0)
        {
            request.Headers.Range = new RangeHeaderValue(existing, null);
        }

        using var response = await _http.SendAsync(request, HttpCompletionOption.ResponseHeadersRead, token);
        if (existing > 0 && response.StatusCode != HttpStatusCode.PartialContent)
        {
            existing = 0;
        }
        response.EnsureSuccessStatusCode();

        await using var source = await response.Content.ReadAsStreamAsync(token);
        await using var destination = new FileStream(
            partPath,
            existing > 0 ? FileMode.Append : FileMode.Create,
            FileAccess.Write,
            FileShare.None,
            bufferSize: 1 << 20,
            useAsync: true);

        var buffer = new byte[1 << 20];
        long fileDone = existing;
        while (true)
        {
            int read = await source.ReadAsync(buffer, token);
            if (read == 0)
            {
                break;
            }
            await destination.WriteAsync(buffer.AsMemory(0, read), token);
            fileDone += read;
            Report(completed + fileDone);
        }

        if (fileDone != file.Size)
        {
            throw new IOException($"Download of {file.Name} ended at {fileDone} of {file.Size} bytes.");
        }
    }

    private static async Task<bool> HashesMatch(string path, Asset file, CancellationToken token)
    {
        await using var stream = File.OpenRead(path);
        byte[] hash = await SHA256.HashDataAsync(stream, token);
        return Convert.ToHexString(hash).Equals(file.Sha256, StringComparison.OrdinalIgnoreCase);
    }

    private void Report(long done)
    {
        int value = (int)Math.Clamp(done * 1000L / Assets.TotalBytes, 0, 1000);
        if (value != _progress.Value)
        {
            _progress.Value = value;
        }

        double percent = done * 100.0 / Assets.TotalBytes;
        _status.Text = $"{done / 1073741824.0:F2} / {Assets.TotalBytes / 1073741824.0:F2} GiB  ({percent:F1}%)";

        var now = _clock.Elapsed;
        double seconds = (now - _lastSample).TotalSeconds;
        if (seconds >= 0.5)
        {
            double speed = (done - _lastBytes) / seconds;
            _lastBytes = done;
            _lastSample = now;
            if (speed > 0)
            {
                double remaining = (Assets.TotalBytes - done) / speed;
                _detail.Text = $"{speed / 1048576.0:F1} MiB/s  -  {TimeSpan.FromSeconds(remaining):hh\\:mm\\:ss} remaining";
            }
        }
    }

    private static void WarnAboutSpace(string downloadDir, string installDir, bool auto)
    {
        long required = Assets.TotalBytes + 1_073_741_824L;
        string installRoot = string.IsNullOrWhiteSpace(installDir)
            ? Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData)
            : installDir;

        long downloadFree = FreeBytes(downloadDir);
        long installFree = FreeBytes(installRoot);
        bool sameDrive = string.Equals(
            Path.GetPathRoot(downloadDir),
            Path.GetPathRoot(installRoot),
            StringComparison.OrdinalIgnoreCase);

        long needed = sameDrive ? required * 2 : required;
        long free = sameDrive ? downloadFree : Math.Min(downloadFree, installFree);
        if (free < needed)
        {
            if (auto)
            {
                throw new IOException($"Not enough free disk space: need {needed / 1073741824.0:F1} GiB, have {free / 1073741824.0:F1} GiB.");
            }

            var result = MessageBox.Show(
                $"This setup needs about {needed / 1073741824.0:F1} GiB free on the selected drive(s), but only " +
                $"{free / 1073741824.0:F1} GiB is available.\n\nContinue anyway?",
                "Not enough free space",
                MessageBoxButtons.YesNo,
                MessageBoxIcon.Warning);
            if (result != DialogResult.Yes)
            {
                throw new OperationCanceledException();
            }
        }
    }

    private static long FreeBytes(string path)
    {
        string root = Path.GetPathRoot(Path.GetFullPath(path))!;
        return new DriveInfo(root).AvailableFreeSpace;
    }

    private static void LaunchGame(string installDir)
    {
        string directory = string.IsNullOrWhiteSpace(installDir)
            ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "CitySample")
            : installDir;
        string exe = Path.Combine(directory, "CitySample.exe");
        if (File.Exists(exe))
        {
            Process.Start(new ProcessStartInfo(exe) { WorkingDirectory = directory, UseShellExecute = true });
        }
    }

    private static void TryDelete(string path)
    {
        try
        {
            if (File.Exists(path))
            {
                File.Delete(path);
            }
        }
        catch
        {
            // Best effort; the next run re-downloads or re-verifies.
        }
    }
}
