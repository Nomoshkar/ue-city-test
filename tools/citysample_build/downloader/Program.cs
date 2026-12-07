namespace CitySampleDownloader;

internal sealed record StartOptions(string? DownloadDir, string? InstallDir, bool Auto)
{
    public static StartOptions Parse(string[] args)
    {
        string? download = null;
        string? install = null;
        bool auto = false;

        for (int i = 0; i < args.Length; i++)
        {
            switch (args[i])
            {
                case "--download-dir" when i + 1 < args.Length:
                    download = args[++i];
                    break;
                case "--install-dir" when i + 1 < args.Length:
                    install = args[++i];
                    break;
                case "--auto":
                    auto = true;
                    break;
            }
        }

        return new StartOptions(download, install, auto);
    }
}

internal static class Program
{
    [STAThread]
    private static void Main(string[] args)
    {
        ApplicationConfiguration.Initialize();
        Application.Run(new MainForm(StartOptions.Parse(args)));
    }
}
