using System.Diagnostics;
using System.Management;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Text.Json;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace DiscHost;

internal sealed class MainForm : Form
{
    private const string Root = @"C:\mud";
    private const string Python = @"C:\Python\Python312\python.exe";
    private const string Pythonw = @"C:\Python\Python312\pythonw.exe";
    private const string Grok = @"C:\Users\Administrator\.grok\bin\grok.exe";
    private const string BloatedSession = "35700e39-0d8a-4232-8b32-f31b349dc70d";
    private const string SettingsPath = @"C:\mud\disc-settings.json";

    private readonly WebView2 _spectator = new() { Dock = DockStyle.Fill, DefaultBackgroundColor = Color.FromArgb(0x12, 0x14, 0x0f) };
    private readonly WebView2 _terminal = new() { Dock = DockStyle.Fill, DefaultBackgroundColor = Color.FromArgb(12, 12, 12) };
    private readonly DarkTabControl _tabs = new()
    {
        Dock = DockStyle.Fill,
        Alignment = TabAlignment.Bottom,
        DrawMode = TabDrawMode.OwnerDrawFixed,
        SizeMode = TabSizeMode.Normal,
        ItemSize = new Size(150, 28),
        Font = new Font("Consolas", 15f, FontStyle.Regular, GraphicsUnit.Pixel),
        BackColor = Color.FromArgb(0x12, 0x14, 0x0f)
    };
    private readonly Label _status = new() { Dock = DockStyle.Bottom, Height = 22, TextAlign = ContentAlignment.MiddleLeft };
    private readonly ConPty _pty = new();
    private WebView2? _research;
    private Button? _saveResearch;
    private Button? _refreshResearch;
    private NameEntryList? _nameList;
    private string _nameKind = "alias";
    private RadioButton? _aliasFilter;
    private RadioButton? _nicknameFilter;
    private RichTextBox? _lootList;
    private RichTextBox? _sellList;
    private RichTextBox? _mountList;
    private RichTextBox? _repairList;
    private RichTextBox? _vaultList;
    private RichTextBox? _bankList;
    private readonly Dictionary<string, CheckBox> _resetBoxes = new();
    private readonly Dictionary<string, CheckBox> _careBoxes = new();
    private readonly Dictionary<string, RadioButton> _currencyRadios = new();
    private bool _nameBusy;
    private bool _resetLoading;
    private const string ResetStepsPath = @"C:\mud\reset-steps.json";
    private FlowLayoutPanel? _sessionBar;
    private FlowLayoutPanel? _agentBar;
    private Button? _sessionConnect;
    private Button? _sessionDisconnect;
    private Button? _agentConnect;
    private Button? _agentDisconnect;
    private Button? _agentSwap;
    private readonly System.Windows.Forms.Timer _stateTimer = new() { Interval = 1000 };
    private bool _terminalReady;
    private bool _barsRevealed;
    private bool _sessionOn;
    private bool _researchBusy;
    private FileSystemWatcher? _researchWatch;
    private Task? _researchReady;
    private double _zoom = 1.0;
    private int _terminalFont = 14;
    private string _agentSession = "";
    private bool _agentWanted;
    private bool _agentRestarting;
    private int _agentMisses;
    private DateTime _agentStartedUtc = DateTime.MinValue;
    private short _cols = 100;
    private short _rows = 30;
    private bool _fullScreen;
    private bool _f11Held;
    private FormBorderStyle _windowBorder = FormBorderStyle.Sizable;
    private FormWindowState _windowState = FormWindowState.Normal;
    private Rectangle _windowBounds;
    private long _fullScreenTick;

    public MainForm()
    {
        Text = "disc";
        Width = 1600;
        Height = 900;
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = Color.FromArgb(18, 18, 18);
        var exe = Environment.ProcessPath;
        if (!string.IsNullOrEmpty(exe))
            Icon = Icon.ExtractAssociatedIcon(exe);
        LoadTextSize();

        var split = new SplitContainer
        {
            Dock = DockStyle.Fill,
            Orientation = Orientation.Vertical,
            SplitterWidth = 1,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f)
        };
        split.Panel1.BackColor = Color.FromArgb(0x12, 0x14, 0x0f);
        split.Panel2.BackColor = Color.FromArgb(0x12, 0x14, 0x0f);
        split.Panel1.Controls.Add(_spectator);
        split.Panel1.Controls.Add(SessionBar());
        split.Panel2.Controls.Add(_tabs);
        Controls.Add(split);
        Controls.Add(_status);

        var agent = new TabPage("Agent") { Padding = Padding.Empty, Margin = Padding.Empty, BackColor = Color.FromArgb(12, 12, 12) };
        _tabs.Padding = Point.Empty;
        agent.Controls.Add(_terminal);
        agent.Controls.Add(AgentBar());
        KeyPreview = true;
        KeyDown += FormKeyDown;
        KeyUp += FormKeyUp;
        _hookProc = HookProc;
        HandleCreated += (_, _) => InstallKeyHook();
        if (IsHandleCreated)
            InstallKeyHook();
        _stateTimer.Tick += (_, _) =>
        {
            PollSession();
            RefreshBars();
            RestartAgentIfDead();
            _ = RunResearchRequestAsync();
        };
        _stateTimer.Start();
        Application.AddMessageFilter(new ZoomFilter(this));
        _tabs.TabPages.Add(agent);
        _tabs.TabPages.Add(new TabPage("Research") { Padding = Padding.Empty, Margin = Padding.Empty, BackColor = Color.FromArgb(0x12, 0x14, 0x0f) });
        _tabs.TabPages.Add(ProcPage("Loot", out _lootList, async () => await RefreshLootAsync()));
        _tabs.TabPages.Add(ProcPage("Sell", out _sellList, async () => await RefreshSellAsync()));
        _tabs.TabPages.Add(ResetPage());
        _tabs.TabPages.Add(MountPage());
        _tabs.TabPages.Add(RepairPage());
        _tabs.TabPages.Add(VaultPage());
        _tabs.TabPages.Add(BankPage());
        _tabs.TabPages.Add(NamesPage());
        _tabs.SelectedIndexChanged += async (_, _) =>
        {
            await ShowResearchAsync();
            await ShowNameTabAsync();
            ShowProcTab();
            if (_tabs.SelectedTab?.Text == "Reset")
                LoadResetBoxes();
            if (_tabs.SelectedTab?.Text == "Mount" || _tabs.SelectedTab?.Text == "Repair")
            {
                LoadCareBoxes();
                ShowCareTab(_tabs.SelectedTab.Text);
            }
            if (_tabs.SelectedTab?.Text == "Vault")
                ShowVaultTab();
            if (_tabs.SelectedTab?.Text == "Bank")
            {
                LoadCurrencyBoxes();
                ShowBankTab();
            }
        };

        _pty.Output += text => BeginInvoke(() => PostTerminal(text));
        _pty.Exited += () => BeginInvoke(OnAgentTerminalClosed);
        _terminal.WebMessageReceived += TerminalMessage;

        Load += async (_, _) => await StartAsync(split);
        FormClosing += (_, _) => QuitOnClose();
        FormClosed += (_, _) =>
        {
            SaveTextSize();
            _researchWatch?.Dispose();
            _stateTimer.Stop();
            if (_hook != IntPtr.Zero)
                UnhookWindowsHookEx(_hook);
            _pty.Dispose();
        };
    }

    private Control SessionBar()
    {
        _sessionBar = MakeBar();
        _sessionConnect = MakeButton("Connect", async () => await ConnectSessionAsync());
        _sessionDisconnect = MakeButton("Disconnect", async () => await DisconnectSessionAsync());
        _sessionBar.Controls.Add(_sessionConnect);
        _sessionBar.Controls.Add(_sessionDisconnect);
        return _sessionBar;
    }

    private Control AgentBar()
    {
        _agentBar = MakeBar();
        _agentConnect = MakeButton("Connect", () => ConnectAgent());
        _agentDisconnect = MakeButton("Disconnect", () => DisconnectAgent());
        _agentSwap = MakeButton("Swap account", async () => await SwapAccountAsync());
        _agentBar.Controls.Add(_agentConnect);
        _agentBar.Controls.Add(_agentDisconnect);
        _agentBar.Controls.Add(_agentSwap);
        return _agentBar;
    }

    private void FormKeyDown(object? sender, KeyEventArgs e)
    {
        if (e.KeyCode == Keys.Menu)
        {
            _barsRevealed = true;
            RefreshBars();
            e.Handled = true;
        }
        else if (e.KeyCode == Keys.Escape)
        {
            _barsRevealed = false;
            RefreshBars();
            e.Handled = true;
        }
        else if (e.KeyCode == Keys.F11)
        {
            HandleAccelerator(Keys.F11);
            e.Handled = true;
            e.SuppressKeyPress = true;
        }
    }

    private void FormKeyUp(object? sender, KeyEventArgs e)
    {
        if (e.KeyCode == Keys.F11)
            _f11Held = false;
    }

    protected override bool ProcessCmdKey(ref Message msg, Keys keyData)
    {
        if (keyData == Keys.F11)
        {
            HandleAccelerator(Keys.F11);
            return true;
        }
        return base.ProcessCmdKey(ref msg, keyData);
    }

    internal void HandleAccelerator(Keys key)
    {
        if (key == Keys.F11)
        {
            if (_f11Held)
                return;
            _f11Held = true;
            ToggleFullScreen();
        }
        else if (key == Keys.Menu)
        {
            _barsRevealed = true;
            RefreshBars();
        }
        else if (key == Keys.Escape)
        {
            _barsRevealed = false;
            RefreshBars();
        }
    }

    internal void ToggleFullScreen()
    {
        var now = Environment.TickCount64;
        if (now - _fullScreenTick < 250)
            return;
        _fullScreenTick = now;

        SuspendLayout();
        try
        {
            if (!_fullScreen)
            {
                _windowBorder = FormBorderStyle;
                _windowState = WindowState;
                _windowBounds = WindowState == FormWindowState.Normal ? Bounds : RestoreBounds;
                FormBorderStyle = FormBorderStyle.None;
                WindowState = FormWindowState.Normal;
                Bounds = Screen.FromControl(this).Bounds;
                WindowState = FormWindowState.Maximized;
                _fullScreen = true;
            }
            else
            {
                WindowState = FormWindowState.Normal;
                FormBorderStyle = _windowBorder;
                Bounds = _windowBounds;
                WindowState = _windowState;
                _fullScreen = false;
            }
        }
        finally
        {
            ResumeLayout(true);
        }
    }

    internal void ChangeTextSize(int direction)
    {
        _zoom = Math.Clamp(_zoom + (direction > 0 ? 0.1 : -0.1), 0.6, 2.4);
        _terminalFont = Math.Clamp(_terminalFont + (direction > 0 ? 1 : -1), 8, 32);
        if (_spectator.CoreWebView2 != null)
            _spectator.ZoomFactor = _zoom;
        if (_research?.CoreWebView2 != null)
            _research.ZoomFactor = _zoom;
        ApplyNameFont();
        if (_terminal.CoreWebView2 != null)
        {
            var payload = JsonSerializer.Serialize(new { type = "font", size = _terminalFont });
            _terminal.CoreWebView2.PostWebMessageAsJson(payload);
        }
        SaveTextSize();
    }

    private void LoadTextSize()
    {
        try
        {
            if (!File.Exists(SettingsPath))
                return;
            using var doc = JsonDocument.Parse(File.ReadAllText(SettingsPath));
            if (doc.RootElement.TryGetProperty("zoom", out var zoom))
                _zoom = Math.Clamp(zoom.GetDouble(), 0.6, 2.4);
            if (doc.RootElement.TryGetProperty("terminalFont", out var font))
                _terminalFont = Math.Clamp(font.GetInt32(), 8, 32);
            if (doc.RootElement.TryGetProperty("agentSession", out var session))
                _agentSession = session.GetString() ?? "";
        }
        catch
        {
        }
    }

    private void SaveTextSize()
    {
        try
        {
            var json = JsonSerializer.Serialize(new { zoom = _zoom, terminalFont = _terminalFont, agentSession = _agentSession });
            File.WriteAllText(SettingsPath, json, new UTF8Encoding(false));
        }
        catch
        {
        }
    }

    private void ApplyTextSize()
    {
        if (_spectator.CoreWebView2 != null)
            _spectator.ZoomFactor = _zoom;
        if (_research?.CoreWebView2 != null)
            _research.ZoomFactor = _zoom;
        if (_terminalReady && _terminal.CoreWebView2 != null)
        {
            var payload = JsonSerializer.Serialize(new { type = "font", size = _terminalFont });
            _terminal.CoreWebView2.PostWebMessageAsJson(payload);
        }
    }

    private int _sessionPollBusy;

    private void PollSession()
    {
        if (Interlocked.Exchange(ref _sessionPollBusy, 1) == 1)
            return;
        ThreadPool.QueueUserWorkItem(_ =>
        {
            try
            {
                var on = ProcessRunning("play_session.py", _sessionOn);
                if (!IsHandleCreated || IsDisposed)
                    return;
                BeginInvoke(() => { _sessionOn = on; });
            }
            catch (Exception)
            {
            }
            finally
            {
                Interlocked.Exchange(ref _sessionPollBusy, 0);
            }
        });
    }

    private void RefreshBars()
    {
        var sessionOn = _sessionOn;
        var agentOn = _pty.Running;
        if (_sessionConnect != null)
            _sessionConnect.Visible = !sessionOn;
        if (_sessionDisconnect != null)
            _sessionDisconnect.Visible = sessionOn;
        if (_agentConnect != null)
            _agentConnect.Visible = !agentOn;
        if (_agentDisconnect != null)
            _agentDisconnect.Visible = agentOn;
        if (_agentSwap != null)
            _agentSwap.Visible = true;
        if (_sessionBar != null)
            _sessionBar.Visible = !sessionOn || _barsRevealed;
        if (_agentBar != null)
            _agentBar.Visible = !agentOn || _barsRevealed;
    }

    private static FlowLayoutPanel MakeBar()
    {
        return new FlowLayoutPanel
        {
            Dock = DockStyle.Top,
            Height = 64,
            Padding = new Padding(8, 10, 8, 10),
            BackColor = Color.FromArgb(0x1c, 0x21, 0x18),
            WrapContents = false
        };
    }

    private static Button MakeButton(string text, Action click)
    {
        var button = StyleButton(text);
        button.Click += (_, _) => click();
        return button;
    }

    private static Button MakeButton(string text, Func<Task> click)
    {
        var button = StyleButton(text);
        button.Click += async (_, _) => await click();
        return button;
    }

    private static Button StyleButton(string text)
    {
        var button = new Button
        {
            Text = text,
            AutoSize = true,
            FlatStyle = FlatStyle.Flat,
            UseVisualStyleBackColor = false,
            BackColor = Color.FromArgb(0x2a, 0x33, 0x24),
            ForeColor = Color.FromArgb(0xe6, 0xd3, 0x9a),
            Font = new Font("Consolas", 15f, FontStyle.Regular, GraphicsUnit.Pixel),
            Padding = new Padding(12, 6, 12, 6),
            Margin = new Padding(0, 0, 8, 0),
            TextAlign = ContentAlignment.MiddleCenter,
            Cursor = Cursors.Hand
        };
        button.FlatAppearance.BorderSize = 1;
        button.FlatAppearance.BorderColor = Color.FromArgb(0x5a, 0x68, 0x48);
        button.FlatAppearance.MouseOverBackColor = Color.FromArgb(0x3d, 0x4a, 0x30);
        button.FlatAppearance.MouseDownBackColor = Color.FromArgb(0x3d, 0x4a, 0x30);
        return button;
    }

    private async Task StartAsync(SplitContainer split)
    {
        split.SplitterDistance = Math.Max(640, (int)(ClientSize.Width * 0.62));
        StartResearchWatch();
        EnsureSpectator();
        await _spectator.EnsureCoreWebView2Async();
        await HookKeysAsync(_spectator);
        _spectator.CoreWebView2.NavigationCompleted += (_, _) => ApplyTextSize();
        _spectator.ZoomFactor = _zoom;
        _spectator.CoreWebView2.Navigate("http://127.0.0.1:8765/");

        await _terminal.EnsureCoreWebView2Async();
        var web = Path.Combine(AppContext.BaseDirectory, "web");
        _terminal.CoreWebView2.SetVirtualHostNameToFolderMapping(
            "disc.terminal",
            web,
            CoreWebView2HostResourceAccessKind.Allow);
        _terminal.CoreWebView2.Navigate("https://disc.terminal/terminal.html");
        RefreshBars();
        if (SessionExists(_agentSession))
        {
            LogAgent("startup resume " + _agentSession);
            ConnectAgent();
        }
        else
            SetStatus("Spectator loaded. Agent is disconnected.");
    }

    private async Task ShowResearchAsync()
    {
        if (_tabs.SelectedTab?.Text != "Research")
            return;
        await EnsureResearchAsync();
        if (_research?.CoreWebView2 != null && (_research.CoreWebView2.Source is null || !_research.CoreWebView2.Source.Contains("google.com", StringComparison.OrdinalIgnoreCase)))
            RefreshResearch();
        SetStatus("Research tab opened.");
    }

    private async Task EnsureResearchAsync()
    {
        if (_researchReady != null)
        {
            await _researchReady;
            return;
        }
        _researchReady = CreateResearchAsync();
        await _researchReady;
    }

    private async Task CreateResearchAsync()
    {
        if (_research != null)
            return;
        var page = FindPage("Research");
        _research = new WebView2 { Dock = DockStyle.Fill };
        _saveResearch = MakeButton("Save", async () => await SaveResearchAsync());
        _refreshResearch = MakeButton("Refresh", () => RefreshResearch());
        var bar = MakeBar();
        bar.Controls.Add(_saveResearch);
        bar.Controls.Add(_refreshResearch);
        page.Controls.Add(_research);
        page.Controls.Add(bar);
        await _research.EnsureCoreWebView2Async();
        _research.CoreWebView2.NavigationCompleted += (_, _) => ApplyTextSize();
        _research.ZoomFactor = _zoom;
        await HookKeysAsync(_research);
    }

    private void RefreshResearch()
    {
        if (_research?.CoreWebView2 == null)
            return;
        _research.CoreWebView2.Navigate("https://www.google.com/search?udm=50");
        SetStatus("Research page refreshed.");
    }

    private async Task SaveResearchAsync()
    {
        var text = await ReadResearchTextAsync();
        var path = SaveResearchText(text, null, null);
        SetStatus("Saved " + path);
    }

    private void StartResearchWatch()
    {
        var folder = Path.Combine(Root, "research");
        Directory.CreateDirectory(folder);
        _researchWatch = new FileSystemWatcher(folder, "request.json")
        {
            NotifyFilter = NotifyFilters.FileName | NotifyFilters.LastWrite
        };
        _researchWatch.Created += (_, _) => BeginInvoke(async () => await RunResearchRequestAsync());
        _researchWatch.Changed += (_, _) => BeginInvoke(async () => await RunResearchRequestAsync());
        _researchWatch.EnableRaisingEvents = true;
        if (File.Exists(Path.Combine(folder, "request.json")))
            BeginInvoke(async () => await RunResearchRequestAsync());
    }

    private async Task RunResearchRequestAsync()
    {
        var requestPath = Path.Combine(Root, "research", "request.json");
        if (_researchBusy || !File.Exists(requestPath))
            return;
        _researchBusy = true;
        string id = "";
        try
        {
            await Task.Delay(200);
            var json = await File.ReadAllTextAsync(requestPath);
            using var doc = JsonDocument.Parse(json);
            id = doc.RootElement.TryGetProperty("id", out var idNode) ? idNode.GetString() ?? "" : "";
            var query = doc.RootElement.TryGetProperty("query", out var queryNode) ? queryNode.GetString() ?? "" : "";
            var context = doc.RootElement.TryGetProperty("context", out var contextNode) ? contextNode.GetString() ?? "" : "";
            File.Delete(requestPath);
            WriteResearchStatus(id, "running", "");
            await EnsureResearchAsync();
            _tabs.SelectedIndex = 1;
            var prompt = string.IsNullOrWhiteSpace(context) ? query : query + "\n\n" + context;
            await SubmitResearchAsync(prompt);
            var text = await WaitForResearchAsync();
            var path = SaveResearchText(text, query, context);
            WriteResearchStatus(id, "done", path);
            SetStatus("Research saved " + path);
        }
        catch (Exception ex)
        {
            WriteResearchStatus(id, "error", ex.Message);
            SetStatus("Research failed.");
        }
        finally
        {
            _researchBusy = false;
            if (File.Exists(requestPath))
                BeginInvoke(async () => await RunResearchRequestAsync());
        }
    }

    private async Task SubmitResearchAsync(string prompt)
    {
        if (_research?.CoreWebView2 == null)
            return;
        var loaded = new TaskCompletionSource<bool>();
        void Done(object? sender, CoreWebView2NavigationCompletedEventArgs e) => loaded.TrySetResult(e.IsSuccess);
        _research.CoreWebView2.NavigationCompleted += Done;
        _research.CoreWebView2.Navigate("https://www.google.com/search?udm=50&q=" + Uri.EscapeDataString(prompt.Length > 1500 ? prompt[..1500] : prompt));
        await Task.WhenAny(loaded.Task, Task.Delay(20000));
        _research.CoreWebView2.NavigationCompleted -= Done;
        await Task.Delay(1500);
        await _research.CoreWebView2.ExecuteScriptAsync(
            "(() => { const buttons=[...document.querySelectorAll('button')]; const hit=buttons.find(b=>/reject all|accept all/i.test(b.innerText||'')); if(hit) hit.click(); })()");
        await Task.Delay(1000);
        var payload = JsonSerializer.Serialize(prompt);
        for (var i = 0; i < 12; i++)
        {
            var submitted = await _research.CoreWebView2.ExecuteScriptAsync(
                "(() => { try { const text=" + payload + "; const box=document.querySelector('textarea') || document.querySelector('[aria-label=\"Ask anything\"]') || document.querySelector('[contenteditable=\"true\"]'); if(!box) return 'nobox'; box.focus(); if(box.isContentEditable) box.textContent=text; else box.value=text; box.dispatchEvent(new Event('input',{bubbles:true})); box.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true})); return 'sent'; } catch (e) { return 'err ' + e; } })()");
            if (submitted != null && submitted.Contains("sent", StringComparison.OrdinalIgnoreCase))
                break;
            await Task.Delay(500);
        }
    }

    private async Task<string> WaitForResearchAsync()
    {
        var last = "";
        var stable = 0;
        for (var i = 0; i < 40; i++)
        {
            await Task.Delay(1000);
            var text = await ReadResearchTextAsync();
            var pending = text.Contains("unusual traffic", StringComparison.OrdinalIgnoreCase)
                || text.Contains("not a robot", StringComparison.OrdinalIgnoreCase)
                || text.Contains("Before you continue to Google", StringComparison.OrdinalIgnoreCase)
                || (text.Contains("What's on your mind?", StringComparison.OrdinalIgnoreCase) && text.Length < 1200);
            if (!pending && text.Length > 400 && text == last)
                stable++;
            else
                stable = 0;
            last = text;
            if (stable >= 3)
                break;
        }
        return last;
    }

    private async Task<string> ReadResearchTextAsync()
    {
        if (_research?.CoreWebView2 == null)
            return "";
        var raw = await _research.CoreWebView2.ExecuteScriptAsync("document.body ? document.body.innerText : ''");
        return JsonSerializer.Deserialize<string>(raw) ?? "";
    }

    private static string SaveResearchText(string text, string? query, string? context)
    {
        var folder = Path.Combine(Root, "research");
        Directory.CreateDirectory(folder);
        var body = text;
        if (!string.IsNullOrWhiteSpace(query))
            body = "query: " + query + "\n\n" + (string.IsNullOrWhiteSpace(context) ? "" : "context:\n" + context + "\n\n") + text;
        var path = Path.Combine(folder, DateTime.Now.ToString("yyyyMMdd-HHmmss") + ".txt");
        File.WriteAllText(path, body, new UTF8Encoding(false));
        File.WriteAllText(Path.Combine(folder, "latest.txt"), body, new UTF8Encoding(false));
        return path;
    }

    private static void WriteResearchStatus(string id, string state, string detail)
    {
        var folder = Path.Combine(Root, "research");
        Directory.CreateDirectory(folder);
        var json = JsonSerializer.Serialize(new { id, state, detail });
        File.WriteAllText(Path.Combine(folder, "status.json"), json, new UTF8Encoding(false));
    }

    private async Task HookKeysAsync(WebView2 view)
    {
        view.WebMessageReceived += PageMessage;
        await view.CoreWebView2.AddScriptToExecuteOnDocumentCreatedAsync(
            "document.addEventListener('keydown',function(e){if(e.key==='Alt'||e.key==='Escape'||e.key==='F11'){if(e.key==='F11'){e.preventDefault();e.stopPropagation();}chrome.webview.postMessage({type:'key',key:e.key});}},true);" +
            "document.addEventListener('keyup',function(e){if(e.key==='F11')chrome.webview.postMessage({type:'keyup',key:e.key});},true);" +
            "document.addEventListener('wheel',function(e){if(!e.ctrlKey)return;e.preventDefault();chrome.webview.postMessage({type:'zoom',direction:e.deltaY<0?1:-1});},{passive:false,capture:true});" +
            "var s=document.createElement('style');s.textContent='::-webkit-scrollbar{width:10px;height:10px;background:#12140f}::-webkit-scrollbar-track{background:#12140f}::-webkit-scrollbar-thumb{background:#3a4230}::-webkit-scrollbar-corner{background:#12140f}';document.documentElement.appendChild(s);");
    }

    private void PageMessage(object? sender, CoreWebView2WebMessageReceivedEventArgs args)
    {
        using var doc = JsonDocument.Parse(args.WebMessageAsJson);
        var root = doc.RootElement;
        if (!root.TryGetProperty("type", out var typeNode))
            return;
        var type = typeNode.GetString();
        if (type == "key" && root.TryGetProperty("key", out var key))
            HandleAccelerator(AcceleratorKey(key.GetString()));
        if (type == "keyup" && root.TryGetProperty("key", out var up) && up.GetString() == "F11")
            _f11Held = false;
        if (type == "zoom" && root.TryGetProperty("direction", out var direction))
            ChangeTextSize(direction.GetInt32());
    }

    private static Keys AcceleratorKey(string? name)
    {
        if (name == "Escape")
            return Keys.Escape;
        if (name == "F11")
            return Keys.F11;
        return Keys.Menu;
    }

    private void TerminalMessage(object? sender, CoreWebView2WebMessageReceivedEventArgs args)
    {
        using var doc = JsonDocument.Parse(args.WebMessageAsJson);
        var root = doc.RootElement;
        var type = root.GetProperty("type").GetString();
        if (type == "ready")
        {
            _terminalReady = true;
            ApplyTextSize();
            return;
        }
        if (type == "in" && root.TryGetProperty("data", out var data))
            _pty.Write(data.GetString() ?? "");
        if (type == "key" && root.TryGetProperty("key", out var key))
            HandleAccelerator(AcceleratorKey(key.GetString()));
        if (type == "keyup" && root.TryGetProperty("key", out var up) && up.GetString() == "F11")
            _f11Held = false;
        if (type == "zoom" && root.TryGetProperty("direction", out var direction))
            ChangeTextSize(direction.GetInt32());
        if (type == "resize")
        {
            _cols = (short)root.GetProperty("cols").GetInt32();
            _rows = (short)root.GetProperty("rows").GetInt32();
            _pty.Resize(_cols, _rows);
        }
    }

    private void PostTerminal(string text)
    {
        if (!_terminalReady || _terminal.CoreWebView2 == null)
            return;
        var payload = JsonSerializer.Serialize(new { type = "out", data = text });
        _terminal.CoreWebView2.PostWebMessageAsJson(payload);
    }

    private async Task ConnectSessionAsync()
    {
        if (ProcessRunning("play_session.py", _sessionOn))
        {
            SetStatus("Play session is already connected.");
            return;
        }
        StartHidden(Python, "-u play_session.py", Root);
        RefreshBars();
        SetStatus("Play session connect started.");
        await Task.CompletedTask;
    }

    private void QuitOnClose()
    {
        if (!ProcessRunning("play_session.py", _sessionOn))
            return;
        File.AppendAllText(Path.Combine(Root, "cmds.txt"), "quit\n", new UTF8Encoding(false));
    }

    private async Task DisconnectSessionAsync()
    {
        if (!ProcessRunning("play_session.py", _sessionOn))
        {
            SetStatus("Play session is already disconnected.");
            return;
        }
        await File.AppendAllTextAsync(Path.Combine(Root, "cmds.txt"), "quit\n", new UTF8Encoding(false));
        SetStatus("Quit queued.");
        for (var i = 0; i < 40 && ProcessRunning("play_session.py", _sessionOn); i++)
            await Task.Delay(500);
        if (ProcessRunning("play_session.py", _sessionOn))
        {
            StopProcesses("play_session.py");
            SetStatus("Play session stopped.");
        }
        else
            SetStatus("Play session disconnected.");
        _barsRevealed = false;
        RefreshBars();
    }

    private void ConnectAgent()
    {
        if (_pty.Running && AgentProcessRunning())
        {
            SetStatus("Agent is already connected.");
            return;
        }
        if (_pty.Running)
            _pty.Stop();
        var resume = SessionExists(_agentSession);
        if (!resume)
        {
            _agentSession = Guid.NewGuid().ToString();
            SaveTextSize();
        }
        _agentWanted = true;
        _agentStartedUtc = DateTime.UtcNow;
        StartAgent((resume ? "-r " : "-s ") + _agentSession);
        _barsRevealed = false;
        RefreshBars();
        SetStatus(resume ? "Agent resumed this session." : "Agent started a new session.");
    }

    private void DisconnectAgent()
    {
        _agentWanted = false;
        _pty.Stop();
        if (_terminal.CoreWebView2 != null)
            _terminal.CoreWebView2.PostWebMessageAsJson("{\"type\":\"clear\"}");
        _barsRevealed = false;
        RefreshBars();
        SetStatus("Agent disconnected.");
    }

    private void OnAgentTerminalClosed()
    {
        if (!_agentWanted || _agentRestarting)
        {
            if (!_agentWanted)
                SetStatus("Agent terminal closed.");
            return;
        }
        if ((DateTime.UtcNow - _agentStartedUtc).TotalSeconds < 30)
            return;
        if (AgentProcessRunning())
            return;
        LogAgent("terminal closed; restarting");
        RestartAgentAfterCrash();
    }

    private void RestartAgentIfDead()
    {
        if (!_agentWanted || _agentRestarting)
            return;
        if ((DateTime.UtcNow - _agentStartedUtc).TotalSeconds < 30)
            return;
        if (AgentProcessRunning())
        {
            _agentMisses = 0;
            return;
        }
        _agentMisses++;
        LogAgent("agent miss " + _agentMisses + " pty=" + _pty.Running + " pid=" + _pty.ProcessId + " exit=" + _pty.ExitCode);
        if (_agentMisses < 8)
            return;
        _agentMisses = 0;
        LogAgent("agent missing for 8 checks; restarting");
        RestartAgentAfterCrash();
    }

    private void RestartAgentAfterCrash()
    {
        if (_agentRestarting)
            return;
        _agentRestarting = true;
        try
        {
            if (_pty.Running)
                _pty.Stop();
            var resume = SessionExists(_agentSession);
            if (!resume)
            {
                _agentSession = Guid.NewGuid().ToString();
                SaveTextSize();
            }
            _agentStartedUtc = DateTime.UtcNow;
            StartAgent((resume ? "-r " : "-s ") + _agentSession);
            _barsRevealed = false;
            RefreshBars();
            SetStatus(resume ? "Agent restarted and resumed this session." : "Agent restarted in a new session.");
        }
        finally
        {
            _agentRestarting = false;
        }
    }

    private bool AgentProcessRunning()
    {
        try
        {
            // The agent is alive while this host still has a grok child.
            // Do not trust the ConPTY process handle alone: a false dead
            // reading was restarting a grok that was still in a turn.
            if (HasDescendant(Environment.ProcessId, "grok"))
                return true;
            var ptyPid = _pty.ProcessId;
            if (ptyPid > 0 && HasDescendant(ptyPid, "grok"))
                return true;
            return false;
        }
        catch (Exception ex)
        {
            LogAgent("process check failed; keeping agent: " + ex.Message);
            return true;
        }
    }

    private static bool HasDescendant(int ancestor, string processName)
    {
        var parents = new Dictionary<int, int>();
        var names = new Dictionary<int, string>();
        var snap = CreateToolhelp32Snapshot(0x00000002, 0);
        if (snap == IntPtr.Zero || snap == new IntPtr(-1))
            throw new InvalidOperationException("Could not snapshot processes.");
        try
        {
            var entry = new PROCESSENTRY32 { dwSize = (uint)Marshal.SizeOf<PROCESSENTRY32>() };
            if (!Process32First(snap, ref entry))
                throw new InvalidOperationException("Could not read the process snapshot.");
            do
            {
                var pid = (int)entry.th32ProcessID;
                parents[pid] = (int)entry.th32ParentProcessID;
                names[pid] = entry.szExeFile ?? "";
            }
            while (Process32Next(snap, ref entry));
        }
        finally
        {
            CloseHandle(snap);
        }

        foreach (var pair in names)
        {
            if (!pair.Value.Equals(processName + ".exe", StringComparison.OrdinalIgnoreCase)
                && !pair.Value.Equals(processName, StringComparison.OrdinalIgnoreCase))
                continue;
            var current = pair.Key;
            for (var i = 0; i < 8 && current > 0; i++)
            {
                if (!parents.TryGetValue(current, out var parent))
                    break;
                if (parent == ancestor)
                    return true;
                if (parent == current)
                    break;
                current = parent;
            }
        }
        return false;
    }

    private static void LogAgent(string message)
    {
        try
        {
            File.AppendAllText(
                Path.Combine(Root, "disc-agent.log"),
                DateTime.UtcNow.ToString("o") + " " + message + Environment.NewLine);
        }
        catch
        {
        }
    }

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct PROCESSENTRY32
    {
        public uint dwSize;
        public uint cntUsage;
        public uint th32ProcessID;
        public IntPtr th32DefaultHeapID;
        public uint th32ModuleID;
        public uint cntThreads;
        public uint th32ParentProcessID;
        public int pcPriClassBase;
        public uint dwFlags;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)]
        public string szExeFile;
    }

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern IntPtr CreateToolhelp32Snapshot(uint flags, uint processId);

    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    private static extern bool Process32First(IntPtr snapshot, ref PROCESSENTRY32 entry);

    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    private static extern bool Process32Next(IntPtr snapshot, ref PROCESSENTRY32 entry);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr handle);

    private static bool SessionExists(string sessionId)
    {
        if (string.IsNullOrWhiteSpace(sessionId) || sessionId == BloatedSession)
            return false;
        var dir = Path.Combine(@"C:\Users\Administrator\.grok\agent-host\sessions", sessionId);
        return File.Exists(Path.Combine(dir, "meta.json")) || File.Exists(Path.Combine(dir, "session.sqlite"));
    }

    private static int ParentProcessId(int pid)
    {
        using var searcher = new ManagementObjectSearcher(
            "SELECT ParentProcessId FROM Win32_Process WHERE ProcessId = " + pid);
        foreach (ManagementObject item in searcher.Get())
            return Convert.ToInt32(item["ParentProcessId"]);
        return 0;
    }

    private static string ProcessCommandLine(int pid)
    {
        using var searcher = new ManagementObjectSearcher(
            "SELECT CommandLine FROM Win32_Process WHERE ProcessId = " + pid);
        foreach (ManagementObject item in searcher.Get())
            return item["CommandLine"]?.ToString() ?? "";
        return "";
    }

    private async Task SwapAccountAsync()
    {
        DisconnectAgent();
        await RunGrokAsync("logout");
        StartAgentCommand("powershell.exe -NoLogo -NoExit -Command \"& '" + Grok + "' login; if ($LASTEXITCODE -eq 0) { & '" + Grok + "' }\"");
        SetStatus("Signed out. Finish the new login in the agent tab.");
    }

    private void StartAgent(string grokArgs)
    {
        StartAgentCommand("\"" + Grok + "\" " + grokArgs);
    }

    private void StartAgentCommand(string command)
    {
        _pty.Start(command, Root, _cols, _rows);
    }

    private static async Task RunGrokAsync(string args)
    {
        var start = new ProcessStartInfo
        {
            FileName = Grok,
            Arguments = args,
            WorkingDirectory = Root,
            UseShellExecute = false,
            CreateNoWindow = true
        };
        using var process = Process.Start(start);
        if (process != null)
            await process.WaitForExitAsync();
    }

    private static void EnsureSpectator()
    {
        if (PortOpen(8765))
            return;
        StartHidden(Pythonw, "-u C:\\mud\\spectator.py", Root);
        for (var i = 0; i < 40 && !PortOpen(8765); i++)
            Thread.Sleep(250);
    }

    private static bool PortOpen(int port)
    {
        try
        {
            using var client = new TcpClient();
            var result = client.BeginConnect("127.0.0.1", port, null, null);
            var ok = result.AsyncWaitHandle.WaitOne(TimeSpan.FromMilliseconds(200));
            if (!ok)
                return false;
            client.EndConnect(result);
            return true;
        }
        catch
        {
            return false;
        }
    }

    private static void StartHidden(string file, string arguments, string directory)
    {
        Process.Start(new ProcessStartInfo
        {
            FileName = file,
            Arguments = arguments,
            WorkingDirectory = directory,
            UseShellExecute = false,
            CreateNoWindow = true
        });
    }

    private static bool ProcessRunning(string script, bool fallback)
    {
        try
        {
            return FindProcesses(script).Count > 0;
        }
        catch
        {
            return fallback;
        }
    }

    private static void StopProcesses(string script)
    {
        foreach (var pid in FindProcesses(script))
        {
            try
            {
                Process.GetProcessById(pid).Kill(true);
            }
            catch
            {
            }
        }
    }

    private static List<int> FindProcesses(string script)
    {
        var found = new List<int>();
        using var search = new ManagementObjectSearcher("SELECT ProcessId, CommandLine FROM Win32_Process WHERE Name = 'python.exe' OR Name = 'pythonw.exe'");
        foreach (ManagementObject item in search.Get())
        {
            using (item)
            {
                var command = item["CommandLine"] as string ?? "";
                if (command.Contains(script, StringComparison.OrdinalIgnoreCase))
                    found.Add(Convert.ToInt32(item["ProcessId"]));
            }
        }
        return found;
    }

    private IntPtr _hook;
    private HookProcDelegate? _hookProc;

    private void InstallKeyHook()
    {
        if (_hook != IntPtr.Zero || _hookProc == null)
            return;
        _hook = SetWindowsHookEx(13, _hookProc, GetModuleHandle(null), 0);
    }

    private void PostAccelerator(Action action)
    {
        if (!IsHandleCreated || IsDisposed || Disposing)
            return;
        try
        {
            BeginInvoke(action);
        }
        catch (InvalidOperationException)
        {
        }
    }

    private IntPtr HookProc(int code, IntPtr wParam, IntPtr lParam)
    {
        try
        {
            if (code >= 0 && IsHandleCreated && !IsDisposed)
            {
                var down = wParam == (IntPtr)0x0100 || wParam == (IntPtr)0x0104;
                var up = wParam == (IntPtr)0x0101 || wParam == (IntPtr)0x0105;
                if (down || up)
                {
                    var info = Marshal.PtrToStructure<KBDLLHOOKSTRUCT>(lParam);
                    var foreground = GetForegroundWindow();
                    if (foreground == Handle || IsChild(Handle, foreground))
                    {
                        if (info.vkCode == (uint)Keys.F11)
                        {
                            if (down)
                                PostAccelerator(() => HandleAccelerator(Keys.F11));
                            else
                                PostAccelerator(() => _f11Held = false);
                            return (IntPtr)1;
                        }
                        if (down && info.vkCode == (uint)Keys.Menu)
                            PostAccelerator(() => HandleAccelerator(Keys.Menu));
                        else if (down && info.vkCode == (uint)Keys.Escape && _barsRevealed)
                            PostAccelerator(() => HandleAccelerator(Keys.Escape));
                    }
                }
            }
        }
        catch
        {
        }
        return CallNextHookEx(_hook, code, wParam, lParam);
    }

    private delegate IntPtr HookProcDelegate(int code, IntPtr wParam, IntPtr lParam);

    [StructLayout(LayoutKind.Sequential)]
    private struct KBDLLHOOKSTRUCT
    {
        public uint vkCode;
        public uint scanCode;
        public uint flags;
        public uint time;
        public IntPtr extra;
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
    private static extern IntPtr GetModuleHandle(string? module);

    [DllImport("user32.dll")]
    private static extern IntPtr SetWindowsHookEx(int id, HookProcDelegate callback, IntPtr module, uint thread);

    [DllImport("user32.dll")]
    private static extern bool UnhookWindowsHookEx(IntPtr hook);

    [DllImport("user32.dll")]
    private static extern IntPtr CallNextHookEx(IntPtr hook, int code, IntPtr wParam, IntPtr lParam);

    [DllImport("user32.dll")]
    private static extern IntPtr GetForegroundWindow();

    [DllImport("user32.dll")]
    private static extern bool IsChild(IntPtr parent, IntPtr child);

    private TabPage FindPage(string title)
    {
        foreach (TabPage page in _tabs.TabPages)
        {
            if (page.Text == title)
                return page;
        }
        throw new InvalidOperationException("Missing tab " + title);
    }

    private TabPage NamePage(string title, out RichTextBox list, Func<Task> refresh)
    {
        var page = new TabPage(title)
        {
            Padding = Padding.Empty,
            Margin = Padding.Empty,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f)
        };
        list = new RichTextBox
        {
            Dock = DockStyle.Fill,
            ReadOnly = true,
            BorderStyle = BorderStyle.None,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
            ForeColor = Color.FromArgb(0xd7, 0xd2, 0xc4),
            Font = new Font("Consolas", _terminalFont, FontStyle.Regular, GraphicsUnit.Pixel),
            DetectUrls = false,
            WordWrap = true,
            ScrollBars = RichTextBoxScrollBars.Vertical
        };
        var bar = MakeBar();
        bar.Controls.Add(MakeButton("Refresh", refresh));
        page.Controls.Add(list);
        page.Controls.Add(bar);
        return page;
    }

    private void ApplyNameFont()
    {
        var font = new Font("Consolas", _terminalFont, FontStyle.Regular, GraphicsUnit.Pixel);
        if (_nameList != null)
            _nameList.SetEntryFont(font);
        if (_lootList != null)
            _lootList.Font = font;
        if (_sellList != null)
            _sellList.Font = font;
        if (_mountList != null)
            _mountList.Font = font;
        if (_repairList != null)
            _repairList.Font = font;
        if (_vaultList != null)
            _vaultList.Font = font;
        if (_bankList != null)
            _bankList.Font = font;
    }

    private TabPage NamesPage()
    {
        var page = new TabPage("Aliases")
        {
            Padding = Padding.Empty,
            Margin = Padding.Empty,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f)
        };
        _nameList = new NameEntryList
        {
            Dock = DockStyle.Fill,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f)
        };
        _nameList.SetEntryFont(new Font("Consolas", _terminalFont, FontStyle.Regular, GraphicsUnit.Pixel));
        _nameList.SetMessage("Press Refresh to load aliases from the game.");
        _nameList.DeleteRequested += async name => await DeleteNameAsync(name);
        var bar = MakeBar();
        _aliasFilter = MakeFilter("Alias", true);
        _nicknameFilter = MakeFilter("Nickname", false);
        _aliasFilter.CheckedChanged += (_, _) => ShowNameFilter("alias");
        _nicknameFilter.CheckedChanged += (_, _) => ShowNameFilter("nickname");
        bar.Controls.Add(_aliasFilter);
        bar.Controls.Add(_nicknameFilter);
        bar.Controls.Add(MakeButton("Refresh", async () => await RefreshNamesAsync(_nameKind)));
        page.Controls.Add(_nameList);
        page.Controls.Add(bar);
        return page;
    }

    private static RadioButton MakeFilter(string text, bool check)
    {
        var radio = new RadioButton
        {
            Text = text,
            Appearance = Appearance.Button,
            AutoSize = true,
            Checked = check,
            FlatStyle = FlatStyle.Flat,
            UseVisualStyleBackColor = false,
            BackColor = Color.FromArgb(0x2a, 0x33, 0x24),
            ForeColor = Color.FromArgb(0xe6, 0xd3, 0x9a),
            Font = new Font("Consolas", 15f, FontStyle.Regular, GraphicsUnit.Pixel),
            Padding = new Padding(12, 6, 12, 6),
            Margin = new Padding(0, 0, 8, 0),
            TextAlign = ContentAlignment.MiddleCenter,
            Cursor = Cursors.Hand
        };
        radio.FlatAppearance.BorderSize = 1;
        radio.FlatAppearance.BorderColor = Color.FromArgb(0x5a, 0x68, 0x48);
        radio.FlatAppearance.CheckedBackColor = Color.FromArgb(0x3d, 0x4a, 0x30);
        radio.FlatAppearance.MouseOverBackColor = Color.FromArgb(0x3d, 0x4a, 0x30);
        radio.FlatAppearance.MouseDownBackColor = Color.FromArgb(0x3d, 0x4a, 0x30);
        return radio;
    }

    private void ShowNameFilter(string command)
    {
        var selected = command == "nickname" ? _nicknameFilter : _aliasFilter;
        if (selected == null || !selected.Checked || _nameKind == command)
            return;
        _nameKind = command;
        _ = ShowNameTabAsync();
    }

    private async Task DeleteNameAsync(string name)
    {
        var noun = _nameKind;
        var answer = MessageBox.Show(
            this,
            "Delete " + noun + " " + name + "?",
            "Confirm delete",
            MessageBoxButtons.YesNo,
            MessageBoxIcon.Warning,
            MessageBoxDefaultButton.Button2);
        if (answer != DialogResult.Yes)
            return;
        if (!ProcessRunning("play_session.py", _sessionOn))
        {
            SetStatus("Play session is disconnected.");
            return;
        }
        QueueLine((noun == "alias" ? "unalias " : "unnickname ") + name);
        SetStatus("Deleted " + noun + " " + name + ".");
        await Task.Delay(700);
        await RefreshNamesAsync(noun);
    }

    private TabPage ProcPage(string title, out RichTextBox list, Func<Task> refresh)
    {
        var page = NamePage(title, out list, refresh);
        foreach (Control control in page.Controls)
        {
            if (control is FlowLayoutPanel bar)
            {
                var script = title == "Loot" ? "loot_now.py" : "_sellhere.py";
                bar.Controls.Add(MakeButton("Execute", () => ExecuteRitual(title, script)));
                break;
            }
        }
        return page;
    }

    private void ExecuteRitual(string title, string script)
    {
        if (!ProcessRunning("play_session.py", _sessionOn))
        {
            SetStatus("Play session is disconnected.");
            return;
        }
        if (RitualRunning())
        {
            SetStatus("A ritual is already running.");
            return;
        }
        StartHidden(Python, "-u C:\\mud\\" + script, Root);
        SetStatus(title + " started.");
    }

    private void ExecuteRitual(string title, string script, string extra)
    {
        if (!ProcessRunning("play_session.py", _sessionOn))
        {
            SetStatus("Play session is disconnected.");
            return;
        }
        if (RitualRunning())
        {
            SetStatus("A ritual is already running.");
            return;
        }
        StartHidden(Python, "-u C:\\mud\\" + script + " " + extra, Root);
        SetStatus(title + " started.");
    }

    private static bool RitualRunning()
    {
        foreach (var script in new[] { "reset.py", "mount_now.py", "repair_now.py", "condition_now.py", "loot_now.py", "_sellhere.py", "_qfil.py", "set_lcur.py" })
        {
            if (FindProcesses(script).Count > 0)
                return true;
        }
        return false;
    }

    private TabPage ResetPage()
    {
        var page = new TabPage("Reset")
        {
            Padding = Padding.Empty,
            Margin = Padding.Empty,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f)
        };
        var panel = new Panel
        {
            Dock = DockStyle.Fill,
            AutoScroll = true,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
            Padding = new Padding(12, 10, 12, 10)
        };
        var y = 8;
        var location = "";
        foreach (var step in ResetSteps)
        {
            if (step.Location != location)
            {
                location = step.Location;
                var header = new Label
                {
                    Text = location,
                    AutoSize = true,
                    ForeColor = Color.FromArgb(0xe6, 0xd3, 0x9a),
                    BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
                    Font = new Font("Consolas", 16f, FontStyle.Regular, GraphicsUnit.Pixel),
                    Location = new Point(8, y)
                };
                panel.Controls.Add(header);
                y += 28;
            }
            if (step.Key.Length == 0)
            {
                var note = new Label
                {
                    Text = step.Label,
                    AutoSize = true,
                    ForeColor = Color.FromArgb(0xd7, 0xd2, 0xc4),
                    BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
                    Font = new Font("Consolas", 15f, FontStyle.Regular, GraphicsUnit.Pixel),
                    Location = new Point(28, y)
                };
                panel.Controls.Add(note);
                y += 28;
                continue;
            }
            var box = new CheckBox
            {
                Text = step.Label,
                AutoSize = true,
                Checked = ResetDefault(step.Key),
                ForeColor = Color.FromArgb(0xd7, 0xd2, 0xc4),
                BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
                Font = new Font("Consolas", 15f, FontStyle.Regular, GraphicsUnit.Pixel),
                Location = new Point(step.Key.StartsWith("local_", StringComparison.Ordinal) ? 48 : 28, y)
            };
            var key = step.Key;
            box.CheckedChanged += (_, _) => SaveResetBoxes();
            _resetBoxes[key] = box;
            panel.Controls.Add(box);
            y += 28;
        }
        var bar = MakeBar();
        bar.Controls.Add(MakeButton("Execute", () => ExecuteRitual("Reset", "reset.py")));
        page.Controls.Add(panel);
        page.Controls.Add(bar);
        LoadResetBoxes();
        return page;
    }

    private TabPage BankPage()
    {
        var page = RitualPage("Bank", out _bankList);
        var panel = new Panel
        {
            Dock = DockStyle.Top,
            Height = 230,
            AutoScroll = true,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
            Padding = new Padding(12, 10, 12, 10)
        };
        var header = new Label
        {
            Text = "Local currency",
            AutoSize = true,
            ForeColor = Color.FromArgb(0xe6, 0xd3, 0x9a),
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
            Font = new Font("Consolas", 16f, FontStyle.Regular, GraphicsUnit.Pixel),
            Location = new Point(8, 8)
        };
        panel.Controls.Add(header);
        var y = 40;
        foreach (var step in CurrencySteps)
        {
            var radio = new RadioButton
            {
                Text = step.Label,
                AutoSize = true,
                Checked = ResetDefault(step.Key),
                ForeColor = Color.FromArgb(0xd7, 0xd2, 0xc4),
                BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
                Font = new Font("Consolas", 15f, FontStyle.Regular, GraphicsUnit.Pixel),
                Location = new Point(28, y)
            };
            radio.CheckedChanged += (_, _) => SaveCurrencyChoice();
            _currencyRadios[step.Key] = radio;
            panel.Controls.Add(radio);
            y += 28;
        }
        page.Controls.Add(_bankList);
        page.Controls.Add(panel);
        LoadCurrencyBoxes();
        _bankList.Text = BankText();
        return page;
    }

    private void ShowBankTab()
    {
        if (_bankList != null && string.IsNullOrWhiteSpace(_bankList.Text))
            _bankList.Text = BankText();
        SetStatus("Bank tab opened.");
    }

    private static string BankText()
    {
        return string.Join(Environment.NewLine, new[]
        {
            "Bank steps",
            "",
            "Location: Bing's Bank, from the Trainer.",
            "Route: northeast, southeast, southeast, northeast",
            "",
            "1. Walk from the Trainer to Bing's Bank.",
            "2. Set lcur from the selected local currency.",
            "   Nicknames: lcur",
            "3. Get money from the backpack, satchel, pouch, and saddlebags.",
            "4. Deposit local currency.",
            "   Commands: deposit lcur money",
            "5. Return to the Trainer.",
            "   Route: southwest, northwest, northwest, southwest",
            "",
            "Reset runs this bank trip when Deposit local currency is ticked."
        });
    }

    private void LoadCurrencyBoxes()
    {
        _resetLoading = true;
        var flags = ReadResetSteps();
        var chosen = "";
        foreach (var step in CurrencySteps)
        {
            if (flags.TryGetValue(step.Key, out var on) && on)
            {
                chosen = step.Key;
                break;
            }
        }
        if (chosen.Length == 0)
            chosen = "local_morporkian";
        foreach (var step in CurrencySteps)
        {
            if (_currencyRadios.TryGetValue(step.Key, out var radio))
                radio.Checked = step.Key == chosen;
        }
        _resetLoading = false;
    }

    private void SaveCurrencyChoice()
    {
        if (_resetLoading)
            return;
        if (!_currencyRadios.Values.Any(radio => radio.Checked))
            return;
        var flags = ReadResetSteps();
        foreach (var step in CurrencySteps)
            flags[step.Key] = _currencyRadios.TryGetValue(step.Key, out var radio) && radio.Checked;
        var json = JsonSerializer.Serialize(flags, new JsonSerializerOptions { WriteIndented = true });
        File.WriteAllText(ResetStepsPath, json + Environment.NewLine, new UTF8Encoding(false));
        if (ProcessRunning("play_session.py", _sessionOn) && !RitualRunning())
            StartHidden(Python, "-u C:\\mud\\set_lcur.py", Root);
        SetStatus("Local currency saved.");
    }

    private static readonly (string Location, string Key, string Label)[] ResetSteps =
    {
        ("Trainer", "coins_dobin", "Get Morporkian coins from dobin"),
        ("Trainer", "train", "Train"),
        ("Trainer", "mount", "Mount"),
        ("Forge", "repair", "Repair"),
        ("Vault", "vault", "Vault"),
        ("Bank", "deposit_local", "Deposit local currency"),
        ("Panels", "stats", "Refresh spectator panels")
    };

    private static readonly (string Key, string Label)[] CurrencySteps =
    {
        ("local_morporkian", "Morporkian"),
        ("local_agatean", "Agatean"),
        ("local_lancre", "Lancre"),
        ("local_ephebe", "Ephebe"),
        ("local_djelibeybi", "Djelibeybi"),
        ("local_sto_lat", "Sto Lat")
    };

    private static bool ResetDefault(string key)
    {
        if (key.StartsWith("local_", StringComparison.Ordinal))
            return key == "local_morporkian";
        return true;
    }

    private void LoadResetBoxes()
    {
        _resetLoading = true;
        var flags = ReadResetSteps();
        foreach (var step in ResetSteps)
        {
            if (step.Key.Length == 0)
                continue;
            if (_resetBoxes.TryGetValue(step.Key, out var box))
                box.Checked = flags.TryGetValue(step.Key, out var on) ? on : ResetDefault(step.Key);
        }
        _resetLoading = false;
    }

    private void SaveResetBoxes()
    {
        if (_resetLoading)
            return;
        var flags = new Dictionary<string, bool>();
        foreach (var step in ResetSteps)
        {
            if (step.Key.Length == 0)
                continue;
            flags[step.Key] = _resetBoxes.TryGetValue(step.Key, out var box) && box.Checked;
        }
        foreach (var step in CurrencySteps)
            flags[step.Key] = _currencyRadios.TryGetValue(step.Key, out var radio) ? radio.Checked : ResetDefault(step.Key);
        foreach (var step in RepairSteps)
            flags[step.Key] = _careBoxes.TryGetValue(step.Key, out var box) ? box.Checked : ReadResetSteps().GetValueOrDefault(step.Key, ResetDefault(step.Key));
        var json = JsonSerializer.Serialize(flags, new JsonSerializerOptions { WriteIndented = true });
        File.WriteAllText(ResetStepsPath, json + Environment.NewLine, new UTF8Encoding(false));
        LoadCareBoxes();
        SetStatus("Reset steps saved.");
    }

    private static readonly (string Key, string Label)[] CareSteps =
    {
        ("mount", "Mount"),
        ("repair_weapons", "Repair weapons"),
        ("repair_armor", "Repair armor"),
        ("repair_leather", "Repair leather"),
        ("repair_cloth", "Repair cloth")
    };

    private static readonly (string Key, string Label)[] RepairSteps =
    {
        ("repair_weapons", "Repair weapons"),
        ("repair_armor", "Repair armor"),
        ("repair_leather", "Repair leather"),
        ("repair_cloth", "Repair cloth")
    };

    private TabPage MountPage()
    {
        var page = RitualPage("Mount", out _mountList);
        var bar = MakeBar();
        bar.Controls.Add(MakeButton("Refresh", async () => await RefreshMountAsync()));
        bar.Controls.Add(MakeButton("Execute", () => ExecuteRitual("Mount", "mount_now.py")));
        page.Controls.Add(_mountList);
        page.Controls.Add(bar);
        _mountList.Text = MountText(LastOneAlias("grm"), LastOneAlias("dgroom"));
        return page;
    }

    private TabPage RepairPage()
    {
        var page = RitualPage("Repair", out _repairList);
        var ticks = RepairTickPanel();
        page.Controls.Add(_repairList);
        page.Controls.Add(ticks);
        LoadCareBoxes();
        _repairList.Text = RepairText();
        return page;
    }

    private TabPage VaultPage()
    {
        var page = RitualPage("Vault", out _vaultList);
        page.Controls.Add(_vaultList);
        _vaultList.Text = VaultText();
        return page;
    }

    private void ShowVaultTab()
    {
        if (_vaultList != null && string.IsNullOrWhiteSpace(_vaultList.Text))
            _vaultList.Text = VaultText();
        SetStatus("Vault tab opened.");
    }

    private Panel RepairTickPanel()
    {
        var ticks = new Panel
        {
            Dock = DockStyle.Top,
            Height = 248,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
            Padding = new Padding(12, 8, 12, 8)
        };
        var location = new Label
        {
            Text = "Location: guild forge, southwest, southwest, northwest from the Trainer",
            AutoSize = true,
            ForeColor = Color.FromArgb(0xe6, 0xd3, 0x9a),
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
            Font = new Font("Consolas", 15f, FontStyle.Regular, GraphicsUnit.Pixel),
            Location = new Point(16, 8)
        };
        ticks.Controls.Add(location);
        var condition = MakeButton("Condition", () => ExecuteRitual("Condition", "condition_now.py"));
        condition.Location = new Point(16, 34);
        ticks.Controls.Add(condition);
        var repairAll = MakeButton("Repair all", () => ExecuteRitual("Repair all", "repair_now.py"));
        repairAll.Location = new Point(168, 34);
        ticks.Controls.Add(repairAll);
        var y = 72;
        foreach (var step in RepairSteps)
        {
            var box = new CheckBox
            {
                Text = step.Label,
                AutoSize = true,
                Checked = ResetDefault(step.Key),
                ForeColor = Color.FromArgb(0xd7, 0xd2, 0xc4),
                BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
                Font = new Font("Consolas", 15f, FontStyle.Regular, GraphicsUnit.Pixel),
                Location = new Point(16, y)
            };
            box.AutoSize = false;
            box.Width = 200;
            box.Height = 28;
            box.CheckedChanged += (_, _) => SaveCareBoxes();
            _careBoxes[step.Key] = box;
            ticks.Controls.Add(box);
            var kind = step.Key["repair_".Length..];
            var execute = MakeButton("Execute", () => ExecuteRitual("Repair " + kind, "repair_now.py", kind));
            execute.Location = new Point(228, y - 2);
            ticks.Controls.Add(execute);
            y += 40;
        }
        return ticks;
    }

    private TabPage RitualPage(string title, out RichTextBox list)
    {
        var page = new TabPage(title)
        {
            Padding = Padding.Empty,
            Margin = Padding.Empty,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f)
        };
        list = new RichTextBox
        {
            Dock = DockStyle.Fill,
            ReadOnly = true,
            BorderStyle = BorderStyle.None,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
            ForeColor = Color.FromArgb(0xd7, 0xd2, 0xc4),
            Font = new Font("Consolas", _terminalFont, FontStyle.Regular, GraphicsUnit.Pixel),
            DetectUrls = false,
            WordWrap = true,
            ScrollBars = RichTextBoxScrollBars.Vertical
        };
        return page;
    }

    private Panel TickPanel((string Key, string Label)[] steps, int height)
    {
        var ticks = new Panel
        {
            Dock = DockStyle.Top,
            Height = height,
            BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
            Padding = new Padding(12, 8, 12, 8)
        };
        var y = 8;
        foreach (var step in steps)
        {
            var box = new CheckBox
            {
                Text = step.Label,
                AutoSize = true,
                Checked = ResetDefault(step.Key),
                ForeColor = Color.FromArgb(0xd7, 0xd2, 0xc4),
                BackColor = Color.FromArgb(0x12, 0x14, 0x0f),
                Font = new Font("Consolas", 15f, FontStyle.Regular, GraphicsUnit.Pixel),
                Location = new Point(16, y)
            };
            box.CheckedChanged += (_, _) => SaveCareBoxes();
            _careBoxes[step.Key] = box;
            ticks.Controls.Add(box);
            y += 28;
        }
        return ticks;
    }

    private void LoadCareBoxes()
    {
        _resetLoading = true;
        var flags = ReadResetSteps();
        foreach (var step in CareSteps)
        {
            if (_careBoxes.TryGetValue(step.Key, out var box))
                box.Checked = flags.TryGetValue(step.Key, out var on) ? on : ResetDefault(step.Key);
        }
        _resetLoading = false;
    }

    private void SaveCareBoxes()
    {
        if (_resetLoading)
            return;
        var flags = ReadResetSteps();
        foreach (var step in RepairSteps)
            flags[step.Key] = _careBoxes.TryGetValue(step.Key, out var box) && box.Checked;
        var json = JsonSerializer.Serialize(flags, new JsonSerializerOptions { WriteIndented = true });
        File.WriteAllText(ResetStepsPath, json + Environment.NewLine, new UTF8Encoding(false));
        LoadResetBoxes();
        SetStatus("Mount and repair steps saved.");
    }

    private void ShowCareTab(string title)
    {
        if (title == "Mount" && _mountList != null && string.IsNullOrWhiteSpace(_mountList.Text))
            _mountList.Text = MountText(LastOneAlias("grm"), LastOneAlias("dgroom"));
        if (title == "Repair" && _repairList != null && string.IsNullOrWhiteSpace(_repairList.Text))
            _repairList.Text = RepairText();
        SetStatus(title + " tab opened.");
    }

    private async Task RefreshMountAsync()
    {
        if (_mountList == null)
            return;
        var grm = await QueryAliasAsync("grm");
        var dgroom = await QueryAliasAsync("dgroom");
        _mountList.Text = MountText(grm, dgroom);
        SetStatus("Mount steps refreshed.");
    }

    private static string MountText(string grm, string dgroom)
    {
        if (string.IsNullOrWhiteSpace(grm))
            grm = "grm: alias not loaded yet. Press Refresh.";
        if (string.IsNullOrWhiteSpace(dgroom))
            dgroom = "dgroom: alias not loaded yet. Press Refresh.";
        return string.Join(Environment.NewLine, new[]
        {
            "Mount steps",
            "",
            "1. Look for the blood bay horse dobin.",
            "   Aliases: none",
            "2. Run grm. It assesses dobin.",
            "   " + grm,
            "   Aliases: grm",
            "3. Read the assess output and update dgroom with only the required steps.",
            "   Hay when fibre is below full. Oats when calories are below full.",
            "   Grooming when cleanliness is below full.",
            "   " + dgroom,
            "   Aliases: dgroom",
            "4. Run dgroom."
        });
    }

    private static string RepairText()
    {
        return string.Join(Environment.NewLine, new[]
        {
            "Repair steps",
            "",
            "Location: guild forge, southwest, southwest, northwest from the Trainer.",
            "",
            "Condition updates kept-item condition and the damage nicknames.",
            "Repair all runs the ticked repair types.",
            "",
            "1. Read kept-item condition, including the sheathed sabre and club.",
            "   Commands: cond all sorting down, cond sabre in scabbard, cond club in belt loop",
            "2. Refresh the damage nicknames for the damaged kept items.",
            "   Nicknames: dmgcloth, dmgleather, dmgsmith",
            "3. Walk from the Trainer to the guild forge.",
            "   Route: southwest, southwest, northwest",
            "4. Repair ticked damaged weapons at the forge.",
            "   Weapons: sabre, club. Draw, fix until top condition, sheathe.",
            "5. Repair ticked damaged armour at the forge.",
            "   Armour: crested steel helm, steel breastplate, mail hauberk.",
            "   Remove, fix until top condition, wear.",
            "6. Mend ticked damaged cloth here with the pouch tools.",
            "   Tools: small silver needle, thread spool",
            "7. Mend ticked damaged leather here with the pouch tools.",
            "   Tools: heavy-duty needle, sinew spool",
            "8. Return to the Trainer.",
            "   Route: southeast, northeast, northeast",
            "9. Read condition again and refresh the damage nicknames.",
            "",
            "Only damaged kept items are repaired. Excellent and perfect items are left alone."
        });
    }

    private static string VaultText()
    {
        return string.Join(Environment.NewLine, new[]
        {
            "Vault steps",
            "",
            "Location: Barbican vault, from the Trainer.",
            "Route: northeast, southeast, northeast, northeast, north, northeast, down, north",
            "",
            "1. Walk from the Trainer to Nella's vault and enter the iron-lined room.",
            "2. Get gold things from the backpack, satchel, and pouch, then put gold things in the drawer.",
            "3. Refill the waterskin from a tea bottle in the drawer.",
            "   Empty tea bottles are dropped. A bottle that still holds tea goes back in the drawer.",
            "4. Hone the sabre.",
            "   Aliases: sharpen",
            "5. Hold local currency in the backpack, put the remaining purse money in the drawer, then get the local currency back.",
            "   Commands: put lcur in backpack, put money in drawer, get money from bp",
            "   Nicknames: lcur",
            "6. Drop empty bottles.",
            "7. Look in the drawer.",
            "8. Return to the Trainer.",
            "   Route: south, up, southwest, south, southwest, southwest, northwest, southwest",
            "",
            "Reset runs these vault steps when the Vault box is ticked."
        });
    }

    private static Dictionary<string, bool> ReadResetSteps()
    {
        var flags = new Dictionary<string, bool>();
        foreach (var step in ResetSteps)
        {
            if (step.Key.Length == 0)
                continue;
            flags[step.Key] = ResetDefault(step.Key);
        }
        foreach (var step in CurrencySteps)
            flags[step.Key] = ResetDefault(step.Key);
        foreach (var step in RepairSteps)
            flags[step.Key] = ResetDefault(step.Key);
        try
        {
            if (!File.Exists(ResetStepsPath))
                return flags;
            using var doc = JsonDocument.Parse(File.ReadAllText(ResetStepsPath));
            foreach (var step in ResetSteps)
            {
                if (step.Key.Length == 0)
                    continue;
                if (doc.RootElement.TryGetProperty(step.Key, out var value) && value.ValueKind is JsonValueKind.True or JsonValueKind.False)
                    flags[step.Key] = value.GetBoolean();
            }
            if (!doc.RootElement.TryGetProperty("vault", out _))
            {
                var oldVault = new[] { "gold", "waterskin", "hone", "vault_except_local", "bottles" };
                var sawOld = false;
                var anyOld = false;
                foreach (var key in oldVault)
                {
                    if (!doc.RootElement.TryGetProperty(key, out var value) || value.ValueKind is not (JsonValueKind.True or JsonValueKind.False))
                        continue;
                    sawOld = true;
                    anyOld |= value.GetBoolean();
                }
                if (sawOld)
                    flags["vault"] = anyOld;
            }
            foreach (var step in CurrencySteps)
            {
                if (doc.RootElement.TryGetProperty(step.Key, out var value) && value.ValueKind is JsonValueKind.True or JsonValueKind.False)
                    flags[step.Key] = value.GetBoolean();
            }
            foreach (var step in RepairSteps)
            {
                if (doc.RootElement.TryGetProperty(step.Key, out var value) && value.ValueKind is JsonValueKind.True or JsonValueKind.False)
                    flags[step.Key] = value.GetBoolean();
            }
        }
        catch (Exception)
        {
        }
        var chosen = "";
        foreach (var step in CurrencySteps)
        {
            if (flags.TryGetValue(step.Key, out var on) && on)
            {
                chosen = step.Key;
                break;
            }
        }
        if (chosen.Length == 0)
            chosen = "local_morporkian";
        foreach (var step in CurrencySteps)
            flags[step.Key] = step.Key == chosen;
        return flags;
    }

    private void ShowProcTab()
    {
        var title = _tabs.SelectedTab?.Text;
        if (title == "Loot" && _lootList != null && string.IsNullOrWhiteSpace(_lootList.Text))
            _lootList.Text = LootText(LastOneAlias("loot"));
        if (title == "Sell" && _sellList != null && string.IsNullOrWhiteSpace(_sellList.Text))
            _sellList.Text = SellText(LastOneAlias("sellbp"), LastOneAlias("sta"), LastOneAlias("stats"));
        if (title == "Loot" || title == "Sell")
            SetStatus(title + " tab opened.");
    }

    private async Task RefreshLootAsync()
    {
        if (_lootList == null)
            return;
        var listing = await QueryAliasAsync("loot");
        _lootList.Text = LootText(listing);
        SetStatus("Loot steps refreshed.");
    }

    private async Task RefreshSellAsync()
    {
        if (_sellList == null)
            return;
        var sellbp = await QueryAliasAsync("sellbp");
        var sta = await QueryAliasAsync("sta");
        var stats = await QueryAliasAsync("stats");
        _sellList.Text = SellText(sellbp, sta, stats);
        SetStatus("Sell steps refreshed.");
    }

    private async Task<string> QueryAliasAsync(string name)
    {
        if (!ProcessRunning("play_session.py", _sessionOn))
        {
            SetStatus("Play session is disconnected.");
            return LastOneAlias(name);
        }
        if (_nameBusy)
            return LastOneAlias(name);
        _nameBusy = true;
        try
        {
            var start = ConsoleLength();
            QueueLine("alias " + name);
            return await Task.Run(() => WaitForOneAlias(name, start));
        }
        finally
        {
            _nameBusy = false;
        }
    }

    private static string WaitForOneAlias(string name, long start)
    {
        var deadline = DateTime.UtcNow.AddSeconds(20);
        while (DateTime.UtcNow < deadline)
        {
            var plain = Plain(ReadConsoleFrom(start));
            var formatted = FormatOneAlias(name, plain);
            if (!string.IsNullOrWhiteSpace(formatted) && plain.Contains("\n>", StringComparison.Ordinal))
                return formatted;
            Thread.Sleep(200);
        }
        return FormatOneAlias(name, Plain(ReadConsoleFrom(start)));
    }

    private static string LastOneAlias(string name)
    {
        var path = Path.Combine(Root, "play-console.txt");
        if (!File.Exists(path))
            return "";
        string text;
        using (var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
        using (var reader = new StreamReader(stream, Encoding.UTF8, true))
            text = reader.ReadToEnd();
        var plain = Plain(text);
        var marker = ">> 'alias " + name + "'";
        var at = plain.LastIndexOf(marker, StringComparison.Ordinal);
        if (at < 0)
            return "";
        return FormatOneAlias(name, plain[at..]);
    }

    private static string FormatOneAlias(string name, string plain)
    {
        var header = name + ":";
        var at = plain.IndexOf(header, StringComparison.OrdinalIgnoreCase);
        if (at < 0)
            return "";
        var lines = new List<string>();
        foreach (var raw in plain[at..].Replace("\r", "").Split('\n'))
        {
            var line = raw.TrimEnd();
            if (line.Contains("return to continue", StringComparison.OrdinalIgnoreCase))
                continue;
            if (line.StartsWith(">> ", StringComparison.Ordinal))
                continue;
            if (line == ">" || line.StartsWith("> ", StringComparison.Ordinal))
                break;
            lines.Add(line);
        }
        return string.Join(" ", lines).Trim();
    }

    private static string LootText(string lootAlias)
    {
        if (string.IsNullOrWhiteSpace(lootAlias))
            lootAlias = "loot: alias not loaded yet. Press Refresh.";
        return string.Join(Environment.NewLine, new[]
        {
            "Loot steps",
            "",
            "1. Sheathe the sabre and club.",
            "   Aliases: sh",
            "2. Run the loot alias.",
            "   " + lootAlias,
            "   Aliases: loot, pib, sta",
            "3. Drop leftover unkept items except worn things, coins, and trinkets.",
            "   Aliases: none",
            "4. Bury dropped items.",
            "   Aliases: none",
            "",
            "All trinkets go to the satchel. Other packed loot goes to the backpack. Coins are stashed on the horse."
        });
    }

    private static string SellText(string sellbp, string sta, string stats)
    {
        if (string.IsNullOrWhiteSpace(sellbp))
            sellbp = "sellbp: alias not loaded yet. Press Refresh.";
        if (string.IsNullOrWhiteSpace(sta))
            sta = "sta: alias not loaded yet. Press Refresh.";
        if (string.IsNullOrWhiteSpace(stats))
            stats = "stats: alias not loaded yet. Press Refresh.";
        return string.Join(Environment.NewLine, new[]
        {
            "Sell steps",
            "",
            "1. Sheathe the sabre and club.",
            "   Aliases: sh",
            "2. Sell unkept carried loot.",
            "   Aliases: none",
            "3. Sell backpack loot one stack at a time.",
            "   " + sellbp,
            "   Aliases: sellbp",
            "4. Add unaccepted items to trashloot max, then drop and bury them.",
            "   Nicknames: trashloot2, trashloot3, and later trashloot nicks",
            "   Aliases: none",
            "5. Put stg in the satchel, then get 1 stg from satchel, sell stg, and put stg in satchel.",
            "   Repeat until every silver thing except needles is sold.",
            "   Nicknames: stg",
            "   Aliases: none",
            "6. Stash coins on the horse.",
            "   " + sta,
            "   Aliases: sta",
            "7. Put any remaining gold things in the satchel.",
            "   Aliases: none",
            "8. Refresh spectator panels.",
            "   " + stats,
            "   Aliases: stats"
        });
    }

    private async Task ShowNameTabAsync()
    {
        if (_tabs.SelectedTab?.Text != "Aliases" || _nameList == null)
            return;
        var command = _nameKind;
        var cached = await Task.Run(() => LastListing(command));
        if (_nameKind != command || _nameList == null)
            return;
        var noun = command == "nickname" ? "nicknames" : "aliases";
        ShowNameEntries(_nameList, cached, "Press Refresh to load " + noun + " from the game.");
        SetStatus(command == "nickname" ? "Nickname filter." : "Alias filter.");
    }

    private async Task RefreshNamesAsync(string command)
    {
        if (_nameBusy)
            return;
        if (_nameList == null)
            return;
        if (!ProcessRunning("play_session.py", _sessionOn))
        {
            SetStatus("Play session is disconnected.");
            return;
        }
        _nameBusy = true;
        SetStatus("Loading " + command + " list.");
        try
        {
            var start = ConsoleLength();
            QueueLine(command);
            var listing = await Task.Run(() => WaitForListing(command, start));
            if (_nameKind == command && _nameList != null)
                ShowNameEntries(_nameList, listing, "The " + command + " list did not arrive.");
            SetStatus(command == "nickname" ? "Nicknames refreshed." : "Aliases refreshed.");
        }
        catch (Exception ex)
        {
            SetStatus("Could not refresh " + command + " list.");
            if (_nameKind == command && _nameList != null)
                _nameList.SetMessage(ex.Message);
        }
        finally
        {
            _nameBusy = false;
        }
    }

    private static void QueueLine(string command)
    {
        File.AppendAllText(Path.Combine(Root, "cmds.txt"), command + "\n", new UTF8Encoding(false));
    }

    private static long ConsoleLength()
    {
        var path = Path.Combine(Root, "play-console.txt");
        return File.Exists(path) ? new FileInfo(path).Length : 0;
    }

    private static string WaitForListing(string command, long start)
    {
        var deadline = DateTime.UtcNow.AddSeconds(45);
        var blanks = 0;
        while (DateTime.UtcNow < deadline)
        {
            var chunk = ReadConsoleFrom(start);
            var plain = Plain(chunk);
            if (ListingDone(command, plain))
                return FormatListing(command, plain);
            if (plain.Contains("return to continue", StringComparison.OrdinalIgnoreCase) && blanks < 20)
            {
                Thread.Sleep(400);
                var again = Plain(ReadConsoleFrom(start));
                if (ListingDone(command, again))
                    return FormatListing(command, again);
                if (again.Contains("return to continue", StringComparison.OrdinalIgnoreCase))
                {
                    QueueLine("[[BLANK]]");
                    blanks++;
                }
            }
            Thread.Sleep(250);
        }
        return FormatListing(command, Plain(ReadConsoleFrom(start)));
    }

    private static bool ListingDone(string command, string plain)
    {
        if (command == "alias")
            return plain.Contains("A total of ", StringComparison.OrdinalIgnoreCase)
                && plain.Contains(" aliases", StringComparison.OrdinalIgnoreCase);
        if (!plain.Contains("You have the following nicknames:", StringComparison.Ordinal))
            return false;
        if (plain.Contains("return to continue", StringComparison.OrdinalIgnoreCase))
        {
            var pager = plain.LastIndexOf("return to continue", StringComparison.OrdinalIgnoreCase);
            var prompt = plain.LastIndexOf("\n>", StringComparison.Ordinal);
            return prompt > pager;
        }
        return plain.Contains("\n>", StringComparison.Ordinal);
    }

    private static string LastListing(string command)
    {
        var path = Path.Combine(Root, "play-console.txt");
        if (!File.Exists(path))
            return "";
        string text;
        using (var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
        using (var reader = new StreamReader(stream, Encoding.UTF8, true))
            text = reader.ReadToEnd();
        var plain = Plain(text);
        var marker = ">> '" + command + "'";
        var at = plain.LastIndexOf(marker, StringComparison.Ordinal);
        if (at < 0)
            return "";
        return FormatListing(command, plain[at..]);
    }

    private static string ReadConsoleFrom(long start)
    {
        var path = Path.Combine(Root, "play-console.txt");
        using var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite);
        if (start > stream.Length)
            start = 0;
        stream.Seek(start, SeekOrigin.Begin);
        using var reader = new StreamReader(stream, Encoding.UTF8, true);
        return reader.ReadToEnd();
    }

    private static string Plain(string text)
    {
        text = Regex.Replace(text, @"\x1b\[[0-9;]*m", "");
        return text.Replace("39;49m", "");
    }

    private static string FormatListing(string command, string plain)
    {
        var header = command == "alias"
            ? "You currently have the following aliases:"
            : "You have the following nicknames:";
        var at = plain.IndexOf(header, StringComparison.Ordinal);
        if (at < 0)
            return "";
        var lines = new List<string>();
        foreach (var raw in plain[at..].Replace("\r", "").Split('\n'))
        {
            var line = raw.TrimEnd();
            if (line.Contains("return to continue", StringComparison.OrdinalIgnoreCase))
                continue;
            if (line.StartsWith(">> ", StringComparison.Ordinal))
                continue;
            if (line == ">" || line.StartsWith("> ", StringComparison.Ordinal))
                break;
            lines.Add(line);
        }
        return string.Join(Environment.NewLine, lines).Trim();
    }

    private static void ShowNameEntries(NameEntryList box, string listing, string missing)
    {
        var entries = ParseNameEntries(listing);
        entries.Sort((left, right) => string.Compare(EntryName(left), EntryName(right), StringComparison.OrdinalIgnoreCase));
        if (entries.Count == 0)
            box.SetMessage(missing);
        else
            box.SetEntries(entries);
    }

    private static string EntryName(string entry)
    {
        var at = entry.IndexOf(':');
        return at < 0 ? entry.Trim() : entry[..at].Trim();
    }

    private static List<string> ParseNameEntries(string listing)
    {
        var entries = new List<string>();
        if (string.IsNullOrWhiteSpace(listing))
            return entries;
        var current = "";
        foreach (var raw in listing.Replace("\r", "").Split('\n'))
        {
            var line = raw.TrimEnd();
            var low = line.Trim().ToLowerInvariant();
            if (low.Length == 0)
                continue;
            if (low.StartsWith("you currently have", StringComparison.Ordinal) || low.StartsWith("you have the following", StringComparison.Ordinal))
                continue;
            if (low.EndsWith("category:", StringComparison.Ordinal) || low.StartsWith("a total of ", StringComparison.Ordinal))
                continue;
            var starts = NameStarts(line);
            if (starts.Count == 0)
            {
                if (current.Length > 0)
                    current += " " + string.Join(" ", line.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries));
                continue;
            }
            if (current.Length > 0)
            {
                entries.Add(current);
                current = "";
            }
            var lead = line[..starts[0]].Trim();
            if (lead.Length > 0)
            {
                current = string.Join(" ", line.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries));
                continue;
            }
            if (starts.Count == 1)
            {
                current = string.Join(" ", line.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries));
                continue;
            }
            for (var i = 0; i < starts.Count; i++)
            {
                var end = i + 1 < starts.Count ? starts[i + 1] : line.Length;
                entries.Add(string.Join(" ", line[starts[i]..end].Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries)));
            }
        }
        if (current.Length > 0)
            entries.Add(current);
        return entries;
    }

    private static List<int> NameStarts(string line)
    {
        var starts = new List<int>();
        var matches = Regex.Matches(line, @"(?:^|\s{2,})([A-Za-z][\w]*):");
        foreach (Match match in matches)
        {
            var name = match.Groups[1];
            starts.Add(name.Index);
        }
        return starts;
    }

    private void SetStatus(string text)
    {
        _status.Text = text;
    }

    private sealed class ZoomFilter : IMessageFilter
    {
        private const int WmMouseWheel = 0x020A;
        private readonly MainForm _form;

        public ZoomFilter(MainForm form)
        {
            _form = form;
        }

        public bool PreFilterMessage(ref Message message)
        {
            if (message.Msg != WmMouseWheel || (Control.ModifierKeys & Keys.Control) == 0)
                return false;
            var delta = (short)((message.WParam.ToInt64() >> 16) & 0xffff);
            _form.ChangeTextSize(delta > 0 ? 1 : -1);
            return true;
        }
    }
}

internal sealed class NameEntryList : Panel
{
    private readonly List<string> _names = new();
    private readonly List<string> _bodies = new();
    private readonly List<int> _tops = new();
    private readonly List<int> _heights = new();
    private Font _font = new("Consolas", 14f, FontStyle.Regular, GraphicsUnit.Pixel);
    private int _expanded = -1;
    private string _message = "";
    private int _nameWidth = 40;
    private const int DeleteWidth = 62;

    public event Func<string, Task>? DeleteRequested;

    public NameEntryList()
    {
        AutoScroll = true;
        DoubleBuffered = true;
        TabStop = true;
    }

    public bool HasEntries => _names.Count > 0;

    public void SetEntryFont(Font font)
    {
        _font = font;
        Rebuild();
    }

    public void SetMessage(string text)
    {
        _names.Clear();
        _bodies.Clear();
        _expanded = -1;
        _message = text;
        Rebuild();
    }

    public void SetEntries(IReadOnlyList<string> entries)
    {
        _names.Clear();
        _bodies.Clear();
        foreach (var entry in entries)
        {
            var at = entry.IndexOf(':');
            if (at < 0)
            {
                _names.Add(entry.Trim());
                _bodies.Add("");
            }
            else
            {
                _names.Add(entry[..at].Trim());
                _bodies.Add(entry[(at + 1)..].Trim());
            }
        }
        _expanded = -1;
        _message = "";
        Rebuild();
    }

    protected override void OnResize(EventArgs eventargs)
    {
        base.OnResize(eventargs);
        Rebuild();
    }

    protected override async void OnMouseClick(MouseEventArgs e)
    {
        base.OnMouseClick(e);
        if (_names.Count == 0)
            return;
        var y = e.Y - AutoScrollPosition.Y;
        for (var i = 0; i < _tops.Count; i++)
        {
            if (y < _tops[i] || y >= _tops[i] + _heights[i])
                continue;
            if (DeleteRect(i, _tops[i] + AutoScrollPosition.Y).Contains(e.Location))
            {
                if (DeleteRequested != null)
                    await DeleteRequested(_names[i]);
                return;
            }
            _expanded = _expanded == i ? -1 : i;
            Rebuild();
            return;
        }
    }

    protected override void OnPaint(PaintEventArgs e)
    {
        base.OnPaint(e);
        e.Graphics.Clear(BackColor);
        if (_names.Count == 0)
        {
            TextRenderer.DrawText(
                e.Graphics,
                _message,
                _font,
                new Rectangle(8, 8, Math.Max(20, ClientSize.Width - 16), 40),
                Color.FromArgb(0xd7, 0xd2, 0xc4),
                TextFormatFlags.Left | TextFormatFlags.Top | TextFormatFlags.WordBreak);
            return;
        }
        var scroll = AutoScrollPosition.Y;
        for (var i = 0; i < _names.Count; i++)
        {
            var top = _tops[i] + scroll;
            var bounds = new Rectangle(6, top, Math.Max(20, ClientSize.Width - 12), _heights[i]);
            if (bounds.Bottom < 0 || bounds.Top > ClientSize.Height)
                continue;
            var expanded = i == _expanded;
            if (expanded)
            {
                using var back = new SolidBrush(Color.FromArgb(0x2a, 0x33, 0x24));
                e.Graphics.FillRectangle(back, bounds);
            }
            var nameColor = expanded ? Color.FromArgb(0xe6, 0xd3, 0x9a) : Color.FromArgb(0xd7, 0xd2, 0xc4);
            var nameBounds = new Rectangle(bounds.X, bounds.Y, _nameWidth, Math.Max(_font.Height + 4, Math.Min(bounds.Height, _font.Height + 8)));
            TextRenderer.DrawText(
                e.Graphics,
                _names[i],
                _font,
                nameBounds,
                nameColor,
                TextFormatFlags.Left | TextFormatFlags.Top | TextFormatFlags.NoPrefix);
            var bodyBounds = BodyRect(bounds);
            var body = _bodies[i];
            if (!expanded)
                body = Ellipsize(body, _font, bodyBounds.Width);
            TextRenderer.DrawText(
                e.Graphics,
                body,
                _font,
                bodyBounds,
                nameColor,
                expanded
                    ? TextFormatFlags.Left | TextFormatFlags.Top | TextFormatFlags.WordBreak | TextFormatFlags.NoPrefix
                    : TextFormatFlags.Left | TextFormatFlags.VerticalCenter | TextFormatFlags.NoPrefix);
            var delete = DeleteRect(i, top);
            using var deleteBack = new SolidBrush(Color.FromArgb(0x2a, 0x33, 0x24));
            e.Graphics.FillRectangle(deleteBack, delete);
            using var deleteBorder = new Pen(Color.FromArgb(0x5a, 0x68, 0x48));
            e.Graphics.DrawRectangle(deleteBorder, delete);
            TextRenderer.DrawText(
                e.Graphics,
                "Delete",
                _font,
                delete,
                Color.FromArgb(0xe6, 0xd3, 0x9a),
                TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.NoPrefix);
        }
    }

    private void Rebuild()
    {
        _tops.Clear();
        _heights.Clear();
        _nameWidth = 40;
        foreach (var name in _names)
        {
            var size = TextRenderer.MeasureText(name, _font, new Size(int.MaxValue, int.MaxValue), TextFormatFlags.NoPrefix);
            _nameWidth = Math.Max(_nameWidth, size.Width + 12);
        }
        var bodyWidth = Math.Max(40, ClientSize.Width - 18 - _nameWidth - DeleteWidth);
        var y = 4;
        var row = Math.Max(22, _font.Height + 8);
        for (var i = 0; i < _names.Count; i++)
        {
            var height = row;
            if (i == _expanded)
            {
                var size = TextRenderer.MeasureText(
                    _bodies[i],
                    _font,
                    new Size(bodyWidth, int.MaxValue),
                    TextFormatFlags.Left | TextFormatFlags.WordBreak | TextFormatFlags.NoPrefix);
                height = Math.Max(row, size.Height + 8);
            }
            _tops.Add(y);
            _heights.Add(height);
            y += height;
        }
        AutoScrollMinSize = new Size(0, y + 4);
        Invalidate();
    }

    private Rectangle BodyRect(Rectangle bounds)
    {
        return new Rectangle(bounds.X + _nameWidth, bounds.Y, Math.Max(20, bounds.Width - _nameWidth - DeleteWidth - 6), bounds.Height);
    }

    private Rectangle DeleteRect(int index, int top)
    {
        var height = Math.Min(_heights[index] - 4, Math.Max(18, _font.Height + 4));
        return new Rectangle(Math.Max(8, ClientSize.Width - DeleteWidth - 8), top + 2, DeleteWidth, height);
    }

    private static string Ellipsize(string text, Font font, int width)
    {
        if (TextRenderer.MeasureText(text, font, new Size(int.MaxValue, int.MaxValue), TextFormatFlags.NoPrefix).Width <= width)
            return text;
        var low = 0;
        var high = text.Length;
        while (low < high)
        {
            var mid = (low + high + 1) / 2;
            var sample = text[..mid] + "...";
            if (TextRenderer.MeasureText(sample, font, new Size(int.MaxValue, int.MaxValue), TextFormatFlags.NoPrefix).Width <= width)
                low = mid;
            else
                high = mid - 1;
        }
        return text[..low] + "...";
    }
}

internal sealed class DarkTabControl : TabControl
{
    private const int WmPaint = 0x000F;
    private const int TcmAdjustRect = 0x1328;

    protected override void WndProc(ref Message m)
    {
        if (m.Msg == TcmAdjustRect && m.WParam == IntPtr.Zero)
        {
            base.WndProc(ref m);
            var rc = Marshal.PtrToStructure<RECT>(m.LParam);
            rc.Left = 0;
            rc.Top = 0;
            rc.Right = Width;
            Marshal.StructureToPtr(rc, m.LParam, false);
            return;
        }
        base.WndProc(ref m);
        if (m.Msg == WmPaint)
            PaintTabs();
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct RECT
    {
        public int Left;
        public int Top;
        public int Right;
        public int Bottom;
    }

    private void PaintTabs()
    {
        using var graphics = CreateGraphics();
        using var strip = new SolidBrush(Color.FromArgb(0x12, 0x14, 0x0f));
        var page = DisplayRectangle;
        graphics.FillRectangle(strip, 0, page.Bottom, Width, Math.Max(0, Height - page.Bottom));
        graphics.FillRectangle(strip, 0, 0, Width, Math.Max(0, page.Top));
        for (var i = 0; i < TabCount; i++)
        {
            var bounds = GetTabRect(i);
            var selected = i == SelectedIndex;
            using var back = new SolidBrush(selected ? Color.FromArgb(0x2a, 0x33, 0x24) : Color.FromArgb(0x12, 0x14, 0x0f));
            graphics.FillRectangle(back, bounds);
            TextRenderer.DrawText(
                graphics,
                TabPages[i].Text,
                Font,
                bounds,
                Color.FromArgb(0xe6, 0xd3, 0x9a),
                TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter);
        }
    }
}
