using System.Runtime.InteropServices;
using System.Text;

namespace DiscHost;

internal sealed class ConPty : IDisposable
{
    private IntPtr _console;
    private IntPtr _inputWrite;
    private IntPtr _outputRead;
    private IntPtr _process;
    private Thread? _reader;
    private bool _disposed;

    public event Action<string>? Output;
    public event Action? Exited;

    public bool Running => _process != IntPtr.Zero && WaitForSingleObject(_process, 0) == 0x00000102;
    public int ProcessId { get; private set; }
    public int Epoch { get; private set; }

    public int ExitCode
    {
        get
        {
            if (_process == IntPtr.Zero)
                return -1;
            return GetExitCodeProcess(_process, out var code) ? unchecked((int)code) : -1;
        }
    }

    public void Start(string commandLine, string workingDirectory, short cols, short rows)
    {
        Stop();
        Epoch++;
        var security = new SECURITY_ATTRIBUTES
        {
            nLength = Marshal.SizeOf<SECURITY_ATTRIBUTES>(),
            bInheritHandle = 1
        };
        const int pipeBytes = 1 << 20;
        if (!CreatePipe(out var inputRead, out _inputWrite, ref security, pipeBytes))
            throw new InvalidOperationException("Could not create the terminal input pipe.");
        if (!CreatePipe(out _outputRead, out var outputWrite, ref security, pipeBytes))
            throw new InvalidOperationException("Could not create the terminal output pipe.");

        var size = new COORD { X = cols, Y = rows };
        var created = CreatePseudoConsole(size, inputRead, outputWrite, 0, out _console);
        CloseHandle(inputRead);
        CloseHandle(outputWrite);
        SetHandleInformation(_inputWrite, 1, 0);
        SetHandleInformation(_outputRead, 1, 0);
        if (created != 0)
            throw new InvalidOperationException("Could not create the pseudoconsole.");

        var startup = new STARTUPINFOEX();
        startup.StartupInfo.cb = Marshal.SizeOf<STARTUPINFOEX>();
        var attrSize = IntPtr.Zero;
        InitializeProcThreadAttributeList(IntPtr.Zero, 1, 0, ref attrSize);
        startup.lpAttributeList = Marshal.AllocHGlobal(attrSize);
        if (!InitializeProcThreadAttributeList(startup.lpAttributeList, 1, 0, ref attrSize))
            throw new InvalidOperationException("Could not prepare the terminal process.");
        if (!UpdateProcThreadAttribute(
                startup.lpAttributeList,
                0,
                (IntPtr)PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE,
                _console,
                (IntPtr)IntPtr.Size,
                IntPtr.Zero,
                IntPtr.Zero))
            throw new InvalidOperationException("Could not attach the pseudoconsole.");

        var processInfo = new PROCESS_INFORMATION();
        var command = new StringBuilder(commandLine);
        if (!CreateProcess(
                null,
                command,
                IntPtr.Zero,
                IntPtr.Zero,
                false,
                EXTENDED_STARTUPINFO_PRESENT | CREATE_UNICODE_ENVIRONMENT,
                IntPtr.Zero,
                workingDirectory,
                ref startup,
                out processInfo))
            throw new InvalidOperationException("Could not start the terminal process.");

        CloseHandle(processInfo.hThread);
        _process = processInfo.hProcess;
        ProcessId = processInfo.dwProcessId;
        DeleteProcThreadAttributeList(startup.lpAttributeList);
        Marshal.FreeHGlobal(startup.lpAttributeList);

        var epoch = Epoch;
        _reader = new Thread(() => ReadLoop(epoch)) { IsBackground = true, Name = "disc-pty" };
        _reader.Start();
    }

    public void Write(string text)
    {
        if (_inputWrite == IntPtr.Zero || string.IsNullOrEmpty(text))
            return;
        var bytes = Encoding.UTF8.GetBytes(text);
        WriteFile(_inputWrite, bytes, bytes.Length, out _, IntPtr.Zero);
    }

    public void Resize(short cols, short rows)
    {
        if (_console == IntPtr.Zero)
            return;
        ResizePseudoConsole(_console, new COORD { X = cols, Y = rows });
    }

    public void Stop()
    {
        Epoch++;
        if (_process != IntPtr.Zero)
        {
            TerminateProcess(_process, 0);
            CloseHandle(_process);
            _process = IntPtr.Zero;
            ProcessId = 0;
        }
        if (_console != IntPtr.Zero)
        {
            ClosePseudoConsole(_console);
            _console = IntPtr.Zero;
        }
        if (_inputWrite != IntPtr.Zero)
        {
            CloseHandle(_inputWrite);
            _inputWrite = IntPtr.Zero;
        }
        if (_outputRead != IntPtr.Zero)
        {
            CloseHandle(_outputRead);
            _outputRead = IntPtr.Zero;
        }
    }

    public void Dispose()
    {
        if (_disposed)
            return;
        _disposed = true;
        Stop();
    }

    private void ReadLoop(int epoch)
    {
        var buffer = new byte[4096];
        var decoder = Encoding.UTF8.GetDecoder();
        var chars = new char[4096];
        var output = _outputRead;
        while (epoch == Epoch && output != IntPtr.Zero && ReadFile(output, buffer, buffer.Length, out var read, IntPtr.Zero) && read > 0)
        {
            var count = decoder.GetChars(buffer, 0, read, chars, 0);
            try
            {
                Output?.Invoke(new string(chars, 0, count));
            }
            catch
            {
            }
        }
        if (epoch == Epoch)
            Exited?.Invoke();
    }

    private const int PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE = 0x00020016;
    private const uint EXTENDED_STARTUPINFO_PRESENT = 0x00080000;
    private const uint CREATE_UNICODE_ENVIRONMENT = 0x00000400;

    [StructLayout(LayoutKind.Sequential)]
    private struct COORD
    {
        public short X;
        public short Y;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct SECURITY_ATTRIBUTES
    {
        public int nLength;
        public IntPtr lpSecurityDescriptor;
        public int bInheritHandle;
    }

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct STARTUPINFO
    {
        public int cb;
        public string? lpReserved;
        public string? lpDesktop;
        public string? lpTitle;
        public int dwX;
        public int dwY;
        public int dwXSize;
        public int dwYSize;
        public int dwXCountChars;
        public int dwYCountChars;
        public int dwFillAttribute;
        public int dwFlags;
        public short wShowWindow;
        public short cbReserved2;
        public IntPtr lpReserved2;
        public IntPtr hStdInput;
        public IntPtr hStdOutput;
        public IntPtr hStdError;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct STARTUPINFOEX
    {
        public STARTUPINFO StartupInfo;
        public IntPtr lpAttributeList;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct PROCESS_INFORMATION
    {
        public IntPtr hProcess;
        public IntPtr hThread;
        public int dwProcessId;
        public int dwThreadId;
    }

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CreatePipe(out IntPtr read, out IntPtr write, ref SECURITY_ATTRIBUTES attributes, int size);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern int CreatePseudoConsole(COORD size, IntPtr input, IntPtr output, uint flags, out IntPtr console);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern int ResizePseudoConsole(IntPtr console, COORD size);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern void ClosePseudoConsole(IntPtr console);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr handle);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetHandleInformation(IntPtr handle, uint mask, uint flags);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetExitCodeProcess(IntPtr process, out uint exitCode);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool ReadFile(IntPtr handle, byte[] buffer, int length, out int read, IntPtr overlapped);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool WriteFile(IntPtr handle, byte[] buffer, int length, out int written, IntPtr overlapped);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint WaitForSingleObject(IntPtr handle, uint milliseconds);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool TerminateProcess(IntPtr process, uint exitCode);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool InitializeProcThreadAttributeList(IntPtr list, int count, int flags, ref IntPtr size);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool UpdateProcThreadAttribute(IntPtr list, uint flags, IntPtr attribute, IntPtr value, IntPtr size, IntPtr previous, IntPtr returnSize);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern void DeleteProcThreadAttributeList(IntPtr list);

    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    private static extern bool CreateProcess(
        string? application,
        StringBuilder command,
        IntPtr processAttributes,
        IntPtr threadAttributes,
        bool inheritHandles,
        uint flags,
        IntPtr environment,
        string? directory,
        ref STARTUPINFOEX startup,
        out PROCESS_INFORMATION process);
}
