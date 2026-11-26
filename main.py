import sys, os, platform, subprocess, socket, shutil, tempfile, time
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QPixmap, QColor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout, QStackedWidget, QLineEdit,
    QScrollArea, QMessageBox, QTextEdit, QProgressBar
)

APP_NAME = "VXSK TWEAK"
ROOT = Path(__file__).resolve().parent

MODULES = {
    "Performance": [
        ("Live System Monitor", "Live CPU, memory and disk overview", "LIVE"),
        ("Windows Game Mode", "Open Windows gaming settings", "READY"),
        ("Startup Apps", "Review startup applications in Task Manager", "READY"),
        ("Task Manager", "Inspect running processes and resource usage", "READY"),
        ("Power Settings", "Open Windows power and battery settings", "READY"),
        ("Background Apps Audit", "Review background processes safely", "BETA"),
        ("CPU Information", "Show processor details", "READY"),
        ("Memory Information", "Show installed and available memory", "READY"),
        ("Disk Overview", "Show disk capacity and free space", "READY"),
        ("Performance Report", "Generate a basic system snapshot", "BETA"),
    ],
    "Gaming Center": [
        ("Game Profiles", "Create a place for per-game settings", "BETA"),
        ("Rocket League Profile", "Rocket League profile workspace", "BETA"),
        ("VALORANT Profile", "VALORANT profile workspace", "BETA"),
        ("League of Legends Profile", "League profile workspace", "BETA"),
        ("Game Detection", "Find common installed game folders", "BETA"),
        ("Game Launcher", "Launch a selected game executable", "PLANNED"),
        ("Fullscreen Optimizations", "Open Windows graphics settings", "READY"),
        ("Xbox Game Bar", "Open Game Bar settings", "READY"),
        ("Capture Settings", "Open Windows capture settings", "READY"),
        ("Gaming Checklist", "Review a safe gaming setup checklist", "READY"),
    ],
    "Network Lab": [
        ("Internet Ping Test", "Test connectivity to a public host", "READY"),
        ("IP Configuration", "Open network configuration output", "READY"),
        ("Network Connections", "Open Windows network settings", "READY"),
        ("DNS Settings", "Open DNS/network settings", "READY"),
        ("Flush DNS", "Clear the local DNS resolver cache", "READY"),
        ("Network Troubleshooter", "Open Windows network troubleshooting", "READY"),
        ("Wi-Fi Settings", "Open Wi-Fi settings", "READY"),
        ("Proxy Settings", "Open proxy configuration", "READY"),
        ("Adapter Overview", "Show network adapter information", "BETA"),
        ("Connection Report", "Generate a simple network report", "BETA"),
    ],
    "System Tools": [
        ("Temporary Files Folder", "Open the current user's temporary folder", "READY"),
        ("Storage Settings", "Open Windows storage settings", "READY"),
        ("Installed Apps", "Open installed applications settings", "READY"),
        ("Device Manager", "Open Windows Device Manager", "READY"),
        ("System Information", "Show Windows system information", "READY"),
        ("Windows Update", "Open Windows Update settings", "READY"),
        ("Display Settings", "Open display settings", "READY"),
        ("Sound Settings", "Open sound settings", "READY"),
        ("Mouse Settings", "Open mouse settings", "READY"),
        ("Keyboard Settings", "Open keyboard settings", "READY"),
    ],
    "Security Center": [
        ("Windows Security", "Open Windows Security", "READY"),
        ("Firewall Status", "Open firewall and network protection", "READY"),
        ("Virus Protection", "Open virus and threat protection", "READY"),
        ("Suspicious File Review", "Choose a file and view basic metadata", "BETA"),
        ("URL Safety Workspace", "A workspace for manual URL review", "PLANNED"),
        ("UAC Settings", "Open User Account Control settings", "READY"),
        ("Privacy Settings", "Open Windows privacy settings", "READY"),
        ("App Permissions", "Open app permissions settings", "READY"),
        ("Security Checklist", "Show a basic security checklist", "READY"),
        ("Defender Update", "Open Windows Security update options", "READY"),
    ],
    "Advanced Tweaks": [
        ("Restore Point Guide", "Open Windows recovery settings", "READY"),
        ("Visual Effects", "Open Windows visual effects settings", "READY"),
        ("Mouse Precision", "Open additional mouse settings", "READY"),
        ("Power Plan Guide", "Open power plan options", "READY"),
        ("Game DVR Settings", "Open capture settings", "READY"),
        ("Notifications", "Open notification settings", "READY"),
        ("Startup Review", "Open startup app controls", "READY"),
        ("Services Console", "Open Services (advanced users)", "READY"),
        ("Registry Backup Guide", "Safety notes before registry changes", "READY"),
        ("Tweak History", "Local session history workspace", "BETA"),
    ],
    "VXSK Ecosystem": [
        ("VXSK Community", "Open the VXSK community Discord", "READY"),
        ("VXSK Website", "Open the VXSK website", "READY"),
        ("Update Center", "Update channel workspace", "PLANNED"),
        ("VXSK Account", "Account integration workspace", "PLANNED"),
        ("Support Center", "Support and feedback workspace", "BETA"),
        ("About VXSK", "Application information", "READY"),
        ("Theme Settings", "Customize the application appearance", "BETA"),
        ("Notifications Center", "Application notifications workspace", "PLANNED"),
        ("Export Settings", "Export application preferences", "PLANNED"),
        ("Import Settings", "Import application preferences", "PLANNED"),
    ],
}
TOTAL = sum(len(v) for v in MODULES.values())

def open_target(target):
    if sys.platform == "win32":
        os.startfile(target)
    else:
        subprocess.Popen(["xdg-open", target])

def run_cmd(args):
    return subprocess.run(args, capture_output=True, text=True, timeout=15, shell=False)

class VXSK(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VXSK TWEAK | EXTREME")
        self.resize(1540, 960)
        self.setMinimumSize(1280, 780)
        saved_theme = "light"
        try:
            saved_theme = (ROOT / "theme.txt").read_text(encoding="utf-8").strip()
        except Exception:
            pass
        self.current_theme = saved_theme if saved_theme in ("dark", "light") else "light"
        self.setStyleSheet(DARK_STYLE if self.current_theme == "dark" else LIGHT_STYLE)
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.pages = {}
        self.build_shell()
        self.show_page("Dashboard")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_stats)
        self.timer.start(2000)

    def build_shell(self):
        shell = QWidget()
        shell.setObjectName("shell")
        root = QHBoxLayout(shell)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(238)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(18, 22, 16, 18)
        sl.setSpacing(7)

        logo = QLabel()
        pix = QPixmap(str(ROOT / "assets" / "vxsk_logo.png"))
        if not pix.isNull():
            logo.setPixmap(pix.scaled(190, 88, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo.setAlignment(Qt.AlignCenter)
        sl.addWidget(logo)

        edition = QLabel("T W E A K   /   N E O")
        edition.setObjectName("edition")
        edition.setAlignment(Qt.AlignCenter)
        sl.addWidget(edition)
        sl.addSpacing(24)

        navs = [
            ("⌂", "Dashboard"), ("◈", "Performance"), ("▣", "Gaming Center"),
            ("⌁", "Network Lab"), ("⚙", "System Tools"),
            ("⬡", "Security Center"), ("✧", "Advanced Tweaks"),
            ("◇", "VXSK Ecosystem"), ("☼", "Settings")
        ]
        self.nav_buttons = {}
        for symbol, name in navs:
            b = QPushButton(f"   {symbol}      {name}")
            b.setObjectName("nav")
            b.setCursor(Qt.PointingHandCursor)
            b.setCheckable(True)
            b.clicked.connect(lambda checked=False, n=name: self.show_page(n))
            self.nav_buttons[name] = b
            sl.addWidget(b)

        sl.addStretch()
        statusbox = QFrame()
        statusbox.setObjectName("sideStatus")
        sb = QVBoxLayout(statusbox)
        sb.setContentsMargins(12, 12, 12, 12)
        live = QLabel("●  SYSTEM ONLINE")
        live.setObjectName("live")
        ver = QLabel("VXSK TWEAK  /  NEO BUILD\nALPHA 0.3  •  WINDOWS")
        ver.setObjectName("sideSmall")
        sb.addWidget(live)
        sb.addWidget(ver)
        sl.addWidget(statusbox)
        root.addWidget(side)

        right = QWidget()
        right.setObjectName("mainArea")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(28, 20, 28, 24)
        rl.setSpacing(18)

        top = QHBoxLayout()
        titlebox = QVBoxLayout()
        self.page_title = QLabel("Dashboard")
        self.page_title.setObjectName("pageTitle")
        subtitle = QLabel("YOUR PC. YOUR RULES. YOUR PERFORMANCE.")
        subtitle.setObjectName("pageSub")
        titlebox.addWidget(self.page_title)
        titlebox.addWidget(subtitle)
        top.addLayout(titlebox)
        top.addStretch()

        self.search = QLineEdit()
        self.search.setPlaceholderText("⌕   Search tools, tweaks, games...")
        self.search.setFixedWidth(310)
        self.search.setFixedHeight(42)
        self.search.textChanged.connect(self.search_modules)
        top.addWidget(self.search)

        self.sys_pill = QLabel("●  READY")
        self.sys_pill.setObjectName("readyPill")
        top.addWidget(self.sys_pill)
        rl.addLayout(top)

        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background:#24243A;border:0;")
        rl.addWidget(divider)

        self.content = QStackedWidget()
        rl.addWidget(self.content, 1)
        root.addWidget(right, 1)
        self.stack.addWidget(shell)
        self.build_pages()

    def build_pages(self):
        self.pages["Dashboard"] = self.dashboard_page()
        self.pages["Settings"] = self.settings_page()
        for category, entries in MODULES.items():
            self.pages[category] = self.module_page(category, entries)
        for name, page in self.pages.items():
            self.content.addWidget(page)

    def page_base(self):
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(0,0,0,0)
        l.setSpacing(18)
        return w, l

    def card(self, title, value, hint):
        f = QFrame()
        f.setObjectName("card")
        l = QVBoxLayout(f)
        a = QLabel(title); a.setObjectName("muted")
        b = QLabel(value); b.setObjectName("metric")
        c = QLabel(hint); c.setObjectName("muted")
        l.addWidget(a); l.addWidget(b); l.addWidget(c)
        return f

    def dashboard_page(self):
        w, l = self.page_base()
        l.setSpacing(16)

        hero = QFrame()
        hero.setObjectName("hero")
        hero.setMinimumHeight(210)
        hl = QHBoxLayout(hero)
        hl.setContentsMargins(28, 24, 28, 24)
        left = QVBoxLayout()
        tag = QLabel("VXSK PERFORMANCE SUITE     /     CONTROL CENTER")
        tag.setObjectName("eyebrow")
        title = QLabel("UNLOCK YOUR\nSYSTEM POTENTIAL")
        title.setObjectName("heroTitle")
        desc = QLabel("A smarter command center for gaming, system insights and safe optimization.")
        desc.setObjectName("heroDesc")
        desc.setWordWrap(True)
        left.addWidget(tag)
        left.addSpacing(8)
        left.addWidget(title)
        left.addWidget(desc)
        left.addStretch()
        hl.addLayout(left, 3)

        logo = QLabel()
        pix = QPixmap(str(ROOT / "assets" / "vxsk_logo.png"))
        if not pix.isNull():
            logo.setPixmap(pix.scaled(290, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo.setAlignment(Qt.AlignCenter)
        logo.setMinimumWidth(300)
        hl.addWidget(logo, 2)
        l.addWidget(hero)

        section = QHBoxLayout()
        label = QLabel("SYSTEM OVERVIEW")
        label.setObjectName("sectionTitle")
        sub = QLabel("LIVE TELEMETRY  /  REFRESH 2 SEC")
        sub.setObjectName("sectionHint")
        section.addWidget(label)
        section.addStretch()
        section.addWidget(sub)
        l.addLayout(section)

        grid = QGridLayout()
        grid.setSpacing(12)
        self.cpu_card = self.card("CPU UTILIZATION", "--", "PROCESSOR LOAD")
        self.ram_card = self.card("MEMORY USAGE", "--", "SYSTEM RAM")
        self.disk_card = self.card("SYSTEM DRIVE", "--", "STORAGE UTILIZATION")
        self.os_card = self.card("PLATFORM", platform.system(), platform.release().upper())
        for i, c in enumerate([self.cpu_card, self.ram_card, self.disk_card, self.os_card]):
            grid.addWidget(c, 0, i)
        l.addLayout(grid)

        row = QHBoxLayout()
        row.setSpacing(14)
        quick = QFrame()
        quick.setObjectName("panel")
        ql = QVBoxLayout(quick)
        ql.setContentsMargins(18, 16, 18, 16)
        qtitle = QLabel("QUICK LAUNCH")
        qtitle.setObjectName("sectionTitle")
        ql.addWidget(qtitle)
        for name, desc in [
            ("Performance", "Live PC monitoring"),
            ("Gaming Center", "Game profiles & settings"),
            ("Network Lab", "Connectivity diagnostics"),
            ("Security Center", "Windows protection tools")
        ]:
            b = QPushButton(f"  ◈   {name}     —     {desc}     ›")
            b.setObjectName("launchRow")
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda checked=False, n=name: self.show_page(n))
            ql.addWidget(b)
        row.addWidget(quick, 3)

        rightpanel = QFrame()
        rightpanel.setObjectName("panel")
        rp = QVBoxLayout(rightpanel)
        rp.setContentsMargins(18, 16, 18, 16)
        rt = QLabel("VXSK CORE")
        rt.setObjectName("sectionTitle")
        rp.addWidget(rt)
        big = QLabel("60")
        big.setObjectName("coreNumber")
        rp.addWidget(big)
        small = QLabel("TOOLS IN THE ALPHA CATALOGUE")
        small.setObjectName("sectionHint")
        rp.addWidget(small)
        rp.addSpacing(8)
        line = QLabel("●  Monitoring ready")
        line.setObjectName("coreLine")
        rp.addWidget(line)
        line2 = QLabel("●  Windows tools connected")
        line2.setObjectName("coreLine")
        rp.addWidget(line2)
        line3 = QLabel("●  Safety-first workflow")
        line3.setObjectName("coreLine")
        rp.addWidget(line3)
        rp.addStretch()
        row.addWidget(rightpanel, 2)
        l.addLayout(row)
        note = QLabel("ALPHA NOTICE  /  Some catalogue entries are still in BETA or PLANNED. No silent registry edits or guaranteed FPS claims.")
        note.setObjectName("notice")
        note.setWordWrap(True)
        l.addWidget(note)
        l.addStretch()
        return w

    def settings_page(self):
        w, l = self.page_base()
        l.setSpacing(16)

        intro = QLabel("PERSONALIZE YOUR VXSK EXPERIENCE")
        intro.setObjectName("eyebrow")
        l.addWidget(intro)

        theme_panel = QFrame()
        theme_panel.setObjectName("panel")
        tl = QVBoxLayout(theme_panel)
        tl.setContentsMargins(22, 20, 22, 20)
        tl.setSpacing(12)

        title = QLabel("Appearance")
        title.setObjectName("sectionTitle")
        subtitle = QLabel("Choose the look of VXSK TWEAK. Your selection applies immediately.")
        subtitle.setObjectName("muted")
        tl.addWidget(title)
        tl.addWidget(subtitle)

        row = QHBoxLayout()
        self.dark_theme_btn = QPushButton("🌙   DARK MODE")
        self.dark_theme_btn.setObjectName("themeChoice")
        self.dark_theme_btn.setCheckable(True)
        self.light_theme_btn = QPushButton("☀   WHITE MODE")
        self.light_theme_btn.setObjectName("themeChoice")
        self.light_theme_btn.setCheckable(True)
        self.dark_theme_btn.clicked.connect(lambda: self.set_theme("dark"))
        self.light_theme_btn.clicked.connect(lambda: self.set_theme("light"))
        row.addWidget(self.dark_theme_btn)
        row.addWidget(self.light_theme_btn)
        tl.addLayout(row)
        l.addWidget(theme_panel)

        info = QFrame()
        info.setObjectName("panel")
        il = QVBoxLayout(info)
        il.setContentsMargins(22, 18, 22, 18)
        h = QLabel("ABOUT THIS BUILD")
        h.setObjectName("sectionTitle")
        txt = QLabel("VXSK TWEAK  •  ALPHA 0.5\\nPython desktop edition\\nTheme preference is saved locally and restored next time.")
        txt.setObjectName("muted")
        txt.setWordWrap(True)
        il.addWidget(h)
        il.addWidget(txt)
        l.addWidget(info)
        l.addStretch()
        self.set_theme(getattr(self, "current_theme", "light"))
        return w

    def set_theme(self, theme):
        self.current_theme = theme
        self.setStyleSheet(DARK_STYLE if theme == "dark" else LIGHT_STYLE)
        if hasattr(self, "dark_theme_btn"):
            self.dark_theme_btn.setChecked(theme == "dark")
            self.light_theme_btn.setChecked(theme == "light")
        # Persist preference without requiring extra packages.
        try:
            (ROOT / "theme.txt").write_text(theme, encoding="utf-8")
        except Exception:
            pass

    def module_page(self, category, entries):
        w, l = self.page_base()
        l.setSpacing(14)
        intro = QLabel(f"{category.upper()}     /     {len(entries):02d} TOOLS")
        intro.setObjectName("eyebrow")
        l.addWidget(intro)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        body = QWidget()
        grid = QGridLayout(body)
        grid.setContentsMargins(2, 2, 8, 12)
        grid.setSpacing(13)
        for i, (name, desc, status) in enumerate(entries):
            f = QFrame()
            f.setObjectName("toolCard")
            f.setMinimumHeight(145)
            fl = QVBoxLayout(f)
            fl.setContentsMargins(16, 14, 16, 14)
            fl.setSpacing(9)
            row = QHBoxLayout()
            icon = QLabel("◈")
            icon.setObjectName("toolIcon")
            n = QLabel(name)
            n.setObjectName("moduleTitle")
            row.addWidget(icon)
            row.addWidget(n)
            row.addStretch()
            s = QLabel(status)
            s.setObjectName("status")
            row.addWidget(s)
            d = QLabel(desc)
            d.setObjectName("muted")
            d.setWordWrap(True)
            d.setMinimumHeight(30)
            btn = QPushButton("OPEN TOOL   →")
            btn.setObjectName("smallAction")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, nm=name, cat=category: self.run_module(cat, nm))
            fl.addLayout(row)
            fl.addWidget(d)
            fl.addStretch()
            fl.addWidget(btn)
            grid.addWidget(f, i // 3, i % 3)
        scroll.setWidget(body)
        l.addWidget(scroll, 1)
        return w

    def show_page(self, name):
        if name in self.pages:
            self.content.setCurrentWidget(self.pages[name])
            self.page_title.setText(name)
            for nav_name, button in getattr(self, "nav_buttons", {}).items():
                button.setChecked(nav_name == name)
            self.search.blockSignals(True)
            self.search.clear()
            self.search.blockSignals(False)

    def search_modules(self, text):
        if not text.strip(): return
        matches = []
        for cat, entries in MODULES.items():
            for name, desc, status in entries:
                if text.lower() in (name + " " + desc + " " + cat).lower():
                    matches.append(f"{cat}  •  {name}  [{status}]")
        # Search feedback appears in the window title to keep navigation simple.
        self.setWindowTitle(f"VXSK TWEAK | {len(matches)} matching module(s)")

    def refresh_stats(self):
        try:
            import psutil
            cpu = f"{psutil.cpu_percent()}%"
            mem = f"{psutil.virtual_memory().percent}%"
            drive = os.getenv("SystemDrive", "C:") + chr(92)
            disk = f"{psutil.disk_usage(drive).percent}%"
            self.set_card_value(self.cpu_card, cpu)
            self.set_card_value(self.ram_card, mem)
            self.set_card_value(self.disk_card, disk)
        except Exception:
            pass

    def set_card_value(self, card, value):
        labels = card.findChildren(QLabel)
        if len(labels) > 1: labels[1].setText(value)

    def run_module(self, category, name):
        actions = {
            "Task Manager": lambda: subprocess.Popen(["taskmgr"]),
            "Device Manager": lambda: subprocess.Popen(["mmc", "devmgmt.msc"]),
            "System Information": lambda: subprocess.Popen(["msinfo32"]),
            "Windows Security": lambda: open_target("windowsdefender:"),
            "Firewall Status": lambda: open_target("windowsdefender://network/"),
            "Virus Protection": lambda: open_target("windowsdefender://threat/"),
            "Windows Update": lambda: open_target("ms-settings:windowsupdate"),
            "Display Settings": lambda: open_target("ms-settings:display"),
            "Sound Settings": lambda: open_target("ms-settings:sound"),
            "Mouse Settings": lambda: open_target("ms-settings:mousetouchpad"),
            "Keyboard Settings": lambda: open_target("ms-settings:typing"),
            "Storage Settings": lambda: open_target("ms-settings:storagesense"),
            "Installed Apps": lambda: open_target("ms-settings:appsfeatures"),
            "Network Connections": lambda: open_target("ms-settings:network"),
            "Wi-Fi Settings": lambda: open_target("ms-settings:network-wifi"),
            "Proxy Settings": lambda: open_target("ms-settings:network-proxy"),
            "Power Settings": lambda: open_target("ms-settings:powersleep"),
            "Windows Game Mode": lambda: open_target("ms-settings:gaming-gamemode"),
            "Xbox Game Bar": lambda: open_target("ms-settings:gaming-gamebar"),
            "Capture Settings": lambda: open_target("ms-settings:gaming-gamedvr"),
            "Visual Effects": lambda: open_target("ms-settings:easeofaccess-display"),
            "Privacy Settings": lambda: open_target("ms-settings:privacy"),
            "App Permissions": lambda: open_target("ms-settings:privacy"),
            "Temporary Files Folder": lambda: open_target(tempfile.gettempdir()),
            "Services Console": lambda: subprocess.Popen(["services.msc"], shell=False),
            "Startup Apps": lambda: subprocess.Popen(["taskmgr"]),
            "Startup Review": lambda: subprocess.Popen(["taskmgr"]),
            "Network Troubleshooter": lambda: open_target("ms-settings:network-status"),
            "Restore Point Guide": lambda: open_target("ms-settings:recovery"),
            "VXSK Community": lambda: open_target("https://discord.gg/7kvHb5Pjk"),
            "VXSK Website": lambda: open_target("https://vxskofficial.github.io/index.html"),
            "About VXSK": lambda: QMessageBox.information(self, "About VXSK", "VXSK TWEAK EXTREME ALPHA 0.2\\nA gaming utility workspace."),
            "Internet Ping Test": self.ping_test,
            "IP Configuration": self.ip_config,
            "Flush DNS": self.flush_dns,
            "CPU Information": self.cpu_info,
            "Memory Information": self.memory_info,
            "Disk Overview": self.disk_info,
            "Security Checklist": self.security_checklist,
            "Gaming Checklist": self.gaming_checklist,
            "Tweak History": lambda: QMessageBox.information(self, "Tweak History", "No system tweaks have been applied in this alpha."),
            "Suspicious File Review": self.file_review,
        }
        try:
            if name in actions:
                actions[name]()
            else:
                QMessageBox.information(self, name, "This module is in the VXSK roadmap and is not active yet. No system changes were made.")
        except Exception as e:
            QMessageBox.critical(self, "Module error", f"{name}\\n\\n{e}")

    def output_box(self, title, text):
        box = QMessageBox(self); box.setWindowTitle(title); box.setText(text[:6000]); box.setStandardButtons(QMessageBox.Ok); box.exec()

    def ping_test(self):
        host = "1.1.1.1"
        r = run_cmd(["ping", "-n" if os.name=="nt" else "-c", "4", host])
        self.output_box("Internet Ping Test", r.stdout or r.stderr or "No output returned.")

    def ip_config(self):
        r = run_cmd(["ipconfig"] if os.name=="nt" else ["ip", "addr"])
        self.output_box("IP Configuration", r.stdout or r.stderr)

    def flush_dns(self):
        if os.name != "nt":
            self.output_box("Flush DNS", "This action is currently Windows-only."); return
        ask = QMessageBox.question(self, "Confirm DNS flush", "Clear the local DNS resolver cache? This is reversible by normal browsing and does not change DNS servers.")
        if ask == QMessageBox.Yes:
            r = run_cmd(["ipconfig", "/flushdns"])
            self.output_box("Flush DNS", r.stdout or r.stderr)

    def cpu_info(self):
        self.output_box("CPU Information", platform.processor() or "CPU name unavailable.")

    def memory_info(self):
        try:
            import psutil
            m=psutil.virtual_memory()
            self.output_box("Memory Information", f"Total: {m.total/1024**3:.1f} GB\\nAvailable: {m.available/1024**3:.1f} GB\\nUsed: {m.percent}%")
        except Exception:
            self.output_box("Memory Information", "Install psutil to enable memory details.")

    def disk_info(self):
        total, used, free = shutil.disk_usage(Path.home().anchor or "/")
        self.output_box("Disk Overview", f"Total: {total/1024**3:.1f} GB\\nUsed: {used/1024**3:.1f} GB\\nFree: {free/1024**3:.1f} GB")

    def security_checklist(self):
        self.output_box("Security Checklist", "• Keep Windows updated\\n• Keep Microsoft Defender enabled\\n• Use a standard account for daily use\\n• Avoid unknown executables\\n• Back up important files\\n• Enable firewall protection")

    def gaming_checklist(self):
        self.output_box("Gaming Checklist", "• Update GPU drivers from the official vendor\\n• Close apps you recognize and do not need\\n• Keep adequate free disk space\\n• Check in-game settings\\n• Avoid unknown 'FPS booster' scripts")

    def file_review(self):
        from PySide6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(self, "Choose a file to inspect")
        if path:
            p=Path(path); st=p.stat()
            self.output_box("File Review", f"Name: {p.name}\\nSize: {st.st_size:,} bytes\\nExtension: {p.suffix or 'none'}\\nModified: {time.ctime(st.st_mtime)}\\n\\nThis is metadata only, not a malware verdict.")

LIGHT_STYLE = """
QMainWindow, QWidget { background:#F7F5FC; color:#241A36; font-family:'Segoe UI'; font-size:13px; }
#sidebar { background:#FFFFFF; border-right:1px solid #E8E0F4; }
#edition, #eyebrow { color:#8B42D6; font-size:10px; font-weight:900; letter-spacing:2px; }
#pageTitle { font-size:27px; font-weight:900; color:#241A36; }
#pageSub { color:#9187A2; font-size:9px; font-weight:800; letter-spacing:1.7px; }
#muted { color:#81768F; font-size:11px; }
QPushButton#nav { text-align:left; padding:13px 10px; border:1px solid transparent; border-radius:9px; color:#776A88; background:transparent; font-size:12px; font-weight:700; }
QPushButton#nav:hover { background:#F5EFFC; color:#55218C; }
QPushButton#nav:checked { color:#6727A8; background:#F0E5FC; border:1px solid #D8BDF4; }
#sideStatus { background:#FAF7FE; border:1px solid #E8DDF5; border-radius:11px; }
#live { color:#269B70; font-size:10px; font-weight:900; }
#sideSmall { color:#9489A2; font-size:9px; line-height:1.5; }
#hero { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #F0E2FF,stop:0.48 #F6F0FF,stop:1 #E8E7FF); border:1px solid #D9C1F4; border-radius:18px; }
#heroTitle { font-size:31px; font-weight:1000; letter-spacing:1px; color:#2A1740; }
#heroDesc { color:#6E5C83; font-size:12px; }
#card { background:#FFFFFF; border:1px solid #E8E0F1; border-radius:13px; padding:11px; }
#metric { font-size:26px; font-weight:900; color:#843DC5; }
#sectionTitle { font-size:13px; font-weight:900; letter-spacing:1.1px; color:#352248; }
#sectionHint { color:#968AA5; font-size:9px; font-weight:800; letter-spacing:1px; }
#panel { background:#FFFFFF; border:1px solid #E8E0F1; border-radius:14px; }
QPushButton#launchRow { text-align:left; padding:12px; background:#FBF9FE; border:1px solid #EEE7F5; border-radius:8px; color:#554465; font-weight:700; }
QPushButton#launchRow:hover { background:#F2E8FC; border-color:#BD91E8; color:#57228D; }
#coreNumber { font-size:43px; font-weight:1000; color:#8B42D6; }
#coreLine { color:#766A86; font-size:11px; }
#notice { background:#F6F0FC; border:1px solid #E2D0F3; border-radius:9px; padding:10px; color:#68547D; font-size:10px; }
#toolCard { background:#FFFFFF; border:1px solid #E8E0F1; border-radius:13px; }
#toolCard:hover { border:1px solid #B78ADD; background:#FEFCFF; }
#moduleTitle { font-size:12px; font-weight:800; color:#332044; }
#toolIcon { color:#9149D3; font-size:19px; font-weight:900; }
#status { color:#8C45CA; font-size:9px; font-weight:900; }
QPushButton#smallAction { background:#F1E5FC; border:1px solid #D7B9F0; border-radius:7px; padding:8px; color:#64289D; font-size:9px; font-weight:900; letter-spacing:1px; }
QPushButton#smallAction:hover { background:#E6D2F8; border-color:#A96AD9; }
QPushButton#themeChoice { background:#F9F5FE; border:1px solid #E2D5F0; border-radius:11px; padding:22px; color:#60417B; font-size:13px; font-weight:900; }
QPushButton#themeChoice:checked { background:#EFE2FB; border:2px solid #9A5BD1; color:#61269A; }
QPushButton#themeChoice:hover { border-color:#B887DF; }
QLineEdit { background:#FFFFFF; border:1px solid #E2D8ED; border-radius:9px; padding:10px 13px; color:#30213F; selection-background-color:#C7A1EB; }
QLineEdit:focus { border:1px solid #A76BD7; }
QScrollArea { border:0; background:transparent; }
QScrollBar:vertical { background:#F4F0F8; width:8px; margin:2px; }
QScrollBar::handle:vertical { background:#D2B7E9; border-radius:4px; min-height:25px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
QMessageBox { background:#FFFFFF; color:#241A36; }
"""

DARK_STYLE = """
QMainWindow, QWidget { background:#090812; color:#F4F0FF; font-family:'Segoe UI'; font-size:13px; }
#sidebar { background:#100D19; border-right:1px solid #30213F; }
#edition, #eyebrow { color:#B78BFF; font-size:10px; font-weight:900; letter-spacing:2px; }
#pageTitle { font-size:27px; font-weight:900; color:#FBF8FF; }
#pageSub { color:#8D829C; font-size:9px; font-weight:800; letter-spacing:1.7px; }
#muted { color:#A49AAF; font-size:11px; }
QPushButton#nav { text-align:left; padding:13px 10px; border:1px solid transparent; border-radius:9px; color:#B4A8C3; background:transparent; font-size:12px; font-weight:700; }
QPushButton#nav:hover { background:#21172E; color:#FFFFFF; }
QPushButton#nav:checked { color:#FFFFFF; background:#332047; border:1px solid #7449A0; }
#sideStatus { background:#191324; border:1px solid #3A2B4C; border-radius:11px; }
#live { color:#71E5B2; font-size:10px; font-weight:900; }
#sideSmall { color:#A49AAF; font-size:9px; line-height:1.5; }
#hero { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #32194C,stop:0.48 #211A39,stop:1 #15142A); border:1px solid #68428B; border-radius:18px; }
#heroTitle { font-size:31px; font-weight:1000; letter-spacing:1px; color:#FFFFFF; }
#heroDesc { color:#D0C1E0; font-size:12px; }
#card { background:#171321; border:1px solid #392B49; border-radius:13px; padding:11px; }
#metric { font-size:26px; font-weight:900; color:#C59AFF; }
#sectionTitle { font-size:13px; font-weight:900; letter-spacing:1.1px; color:#F0E8FA; }
#sectionHint { color:#A49AAF; font-size:9px; font-weight:800; letter-spacing:1px; }
#panel { background:#171321; border:1px solid #392B49; border-radius:14px; }
QPushButton#launchRow { text-align:left; padding:12px; background:#21192D; border:1px solid #3A2B49; border-radius:8px; color:#D4C8E1; font-weight:700; }
QPushButton#launchRow:hover { background:#38244D; border-color:#9B69C7; color:#FFFFFF; }
#coreNumber { font-size:43px; font-weight:1000; color:#C39AFF; }
#coreLine { color:#C1B4D0; font-size:11px; }
#notice { background:#21182D; border:1px solid #52386D; border-radius:9px; padding:10px; color:#D0C0E0; font-size:10px; }
#toolCard { background:#171321; border:1px solid #392B49; border-radius:13px; }
#toolCard:hover { border:1px solid #9B69C7; background:#20182B; }
#moduleTitle { font-size:12px; font-weight:800; color:#F3ECFA; }
#toolIcon { color:#C29AFF; font-size:19px; font-weight:900; }
#status { color:#C39AFF; font-size:9px; font-weight:900; }
QPushButton#smallAction { background:#38244D; border:1px solid #704A91; border-radius:7px; padding:8px; color:#F0E4FF; font-size:9px; font-weight:900; letter-spacing:1px; }
QPushButton#smallAction:hover { background:#4A2E66; border-color:#BB8BE8; }
QPushButton#themeChoice { background:#21192D; border:1px solid #49365C; border-radius:11px; padding:22px; color:#E1D3EF; font-size:13px; font-weight:900; }
QPushButton#themeChoice:checked { background:#42275B; border:2px solid #B78BFF; color:#FFFFFF; }
QPushButton#themeChoice:hover { border-color:#B887DF; }
QLineEdit { background:#171321; border:1px solid #49365C; border-radius:9px; padding:10px 13px; color:#FFFFFF; selection-background-color:#76509B; }
QLineEdit:focus { border:1px solid #B78BFF; }
QScrollArea { border:0; background:transparent; }
QScrollBar:vertical { background:#100D19; width:8px; margin:2px; }
QScrollBar::handle:vertical { background:#62477A; border-radius:4px; min-height:25px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
QMessageBox { background:#171321; color:#F4F0FF; }
"""

def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    win = VXSK()
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        import traceback
        print("VXSK TWEAK failed to start:")
        traceback.print_exc()
        input("\\nPress ENTER to close...")
