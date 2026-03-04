import sys
from server import MQTTServer
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QGroupBox, QFrame, QListWidget, QStackedWidget,
    QGraphicsOpacityEffect, QSplitter, QTableWidget, QTableWidgetItem, QHeaderView
)

from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect, QPoint, QThread, pyqtSignal, pyqtSlot, QTimer
class ServerWorker(QThread):
    sig_packet = pyqtSignal(dict)
    sig_conn = pyqtSignal(bool, str)

    def __init__(self, host="127.0.0.1", port=1883):
        super().__init__()
        self.server = MQTTServer(host, port, 
                                 on_packet=self.handle_packet,
                                 on_connect=self.handle_connect,
                                 on_disconnect=self.handle_disconnect)

    def handle_packet(self, packet):
        self.sig_packet.emit(packet)

    def handle_connect(self, addr):
        conn_str = f"{addr[0]}:{addr[1]}"
        self.sig_conn.emit(True, conn_str)

    def handle_disconnect(self, addr):
        conn_str = f"{addr[0]}:{addr[1]}"
        self.sig_conn.emit(False, conn_str)
    def run(self):
        self.server.start()
    def stop(self):
        self.server.stop()
        self.quit()
        self.wait()
class MQTTInterface(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MQTT v5 Tool - Dark UI")
        self.resize(1200, 700)
        self.fadeAnim = None
        self.navAnim = None
        self.topics_data = {}  
        self.active_connections = 0
        self.total_subscriptions = 0
        self.client_last_src = {}
        
        # Server thread
        self.server_worker = ServerWorker()
        self.server_worker.sig_packet.connect(self.process_packet)
        self.server_worker.sig_conn.connect(self.process_connection)
        self.server_worker.start()

        # SIDEBAR
        mainLayout = QHBoxLayout(self)
        mainLayout.setContentsMargins(0, 0, 0, 0)
        mainLayout.setSpacing(0)
        
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setMinimumWidth(220)
        self.sidebar.setMaximumWidth(220)
        sidebarLayout = QVBoxLayout(self.sidebar)
        sidebarLayout.setContentsMargins(16, 16, 16, 16)
        sidebarLayout.setSpacing(12)
        
        self.lblTitle = QLabel("MQTT Tool")
        self.lblTitle.setObjectName("AppTitle")
        sidebarLayout.addWidget(self.lblTitle)
        sidebarLayout.addSpacing(10)
        
        self.btnDashboard = QPushButton("Dashboard")
        self.btnTopics = QPushButton("Topics")
        self.btnMessages = QPushButton("Messages")
        self.btnSessions = QPushButton("Sessions")
        self.btnInfo = QPushButton("Info")
        self.navButtons = [
            self.btnDashboard,
            self.btnTopics,
            self.btnMessages,
            self.btnSessions,
            self.btnInfo,
        ]
        for btn in self.navButtons:
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setMinimumHeight(36)
        self.btnDashboard.setChecked(True)
        sidebarLayout.addWidget(self.btnDashboard)
        sidebarLayout.addWidget(self.btnTopics)
        sidebarLayout.addWidget(self.btnMessages)
        sidebarLayout.addWidget(self.btnSessions)
        sidebarLayout.addWidget(self.btnInfo)
        sidebarLayout.addStretch()
        self.lblFooter = QLabel("Status: Idle")
        self.lblFooter.setObjectName("SidebarFooter")
        sidebarLayout.addWidget(self.lblFooter)

        self.navIndicator = QFrame(self.sidebar)
        self.navIndicator.setObjectName("NavIndicator")
        self.navIndicator.setGeometry(6, 0, 4, 36)
        self.navIndicator.raise_()
        
        #PAGES  ------------------

        self.pages = QStackedWidget()
        
        # DASHBOARD
        self.pageDashboard = QWidget()
        dashLayout = QVBoxLayout(self.pageDashboard)
        dashLayout.setContentsMargins(16, 16, 16, 16)
        dashLayout.setSpacing(14)
        dashTitle = QLabel("Dashboard")
        dashTitle.setStyleSheet("font-size: 20pt; font-weight: bold;")
        dashLayout.addWidget(dashTitle)
        statsCards = QHBoxLayout()
        statsCards.setSpacing(14)
        cardConn = QFrame()
        cardConn.setObjectName("CardConn")
        cardConnLayout = QVBoxLayout(cardConn)
        cardConnLayout.setContentsMargins(20, 20, 20, 20)

        lblConnTitle = QLabel("Active Connections")
        lblConnTitle.setStyleSheet("font-size: 10pt; color: #eeeeee;")
        self.lblConnBig = QLabel("0")
        self.lblConnBig.setStyleSheet("font-size: 42pt; font-weight: bold; color: white;")
        lblConnFooter = QLabel("Connections")
        lblConnFooter.setStyleSheet("font-size: 9pt; color: #cccccc;")
        cardConnLayout.addWidget(lblConnTitle)
        cardConnLayout.addWidget(self.lblConnBig)
        cardConnLayout.addWidget(lblConnFooter)
        cardConnLayout.addStretch()
        cardTopics = QFrame()
        cardTopics.setObjectName("CardTopics")
        cardTopicsLayout = QVBoxLayout(cardTopics)
        cardTopicsLayout.setContentsMargins(20, 20, 20, 20)

        lblTopicTitle = QLabel("Active Topics")
        lblTopicTitle.setStyleSheet("font-size: 10pt; color: #eeeeee;")
        self.lblTopicsBig = QLabel("0")
        self.lblTopicsBig.setStyleSheet("font-size: 42pt; font-weight: bold; color: white;")
        lblTopicsFooter = QLabel("Topics")
        lblTopicsFooter.setStyleSheet("font-size: 9pt; color: #cccccc;")
        cardTopicsLayout.addWidget(lblTopicTitle)
        cardTopicsLayout.addWidget(self.lblTopicsBig)
        cardTopicsLayout.addWidget(lblTopicsFooter)
        cardTopicsLayout.addStretch()
        cardSubs = QFrame()
        cardSubs.setObjectName("CardSubs")
        cardSubsLayout = QVBoxLayout(cardSubs)
        cardSubsLayout.setContentsMargins(20, 20, 20, 20)

        lblSubsTitle = QLabel("Active Subscriptions")
        lblSubsTitle.setStyleSheet("font-size: 10pt; color: #eeeeee;")
        self.lblSubsBig = QLabel("0")
        self.lblSubsBig.setStyleSheet("font-size: 42pt; font-weight: bold; color: white;")
        lblSubsFooter = QLabel("Subscriptions")
        lblSubsFooter.setStyleSheet("font-size: 9pt; color: #cccccc;")
        cardSubsLayout.addWidget(lblSubsTitle)
        cardSubsLayout.addWidget(self.lblSubsBig)
        cardSubsLayout.addWidget(lblSubsFooter)
        cardSubsLayout.addStretch()
        statsCards.addWidget(cardConn)
        statsCards.addWidget(cardTopics)
        statsCards.addWidget(cardSubs)
        dashLayout.addLayout(statsCards)
        
        lastMsgBox = QGroupBox("Ultimele mesaje publicate")
        lastMsgLayout = QVBoxLayout(lastMsgBox)
        lastMsgLayout.setContentsMargins(8, 16, 8, 8)
        self.tableLastMessages = QTableWidget(0, 3)
        self.tableLastMessages.setHorizontalHeaderLabels(["Topic", "Mesaj", "Sursă"])
        header = self.tableLastMessages.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.tableLastMessages.verticalHeader().setVisible(False)
        self.tableLastMessages.setWordWrap(True)
        self.tableLastMessages.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        lastMsgLayout.addWidget(self.tableLastMessages)
        dashLayout.addWidget(lastMsgBox)
        dashLayout.addStretch()
        
        # TOPICS

        self.pageTopics = QWidget()
        topicsLayout = QVBoxLayout(self.pageTopics)
        topicsLayout.setContentsMargins(16, 16, 16, 16)
        topicsLayout.setSpacing(10)
        topicsTitle = QLabel("Topics")
        topicsTitle.setStyleSheet("font-size: 18pt; margin-bottom: 4px;")
        topicsLayout.addWidget(topicsTitle)
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(4)
        leftWidget = QWidget()
        leftLayout = QVBoxLayout(leftWidget)
        leftLayout.setContentsMargins(0, 0, 0, 0)
        leftLayout.setSpacing(6)
        lblAllTopics = QLabel("Toate topic-urile")
        self.listTopics = QListWidget()
        leftLayout.addWidget(lblAllTopics)
        leftLayout.addWidget(self.listTopics)
        self.listTopics.itemClicked.connect(self.onTopicSelected)
        rightWidget = QWidget()
        rightLayout = QVBoxLayout(rightWidget)
        rightLayout.setContentsMargins(0, 0, 0, 0)
        rightLayout.setSpacing(6)
        vSplitter = QSplitter(Qt.Vertical)
        vSplitter.setHandleWidth(4)
        topicSubBox = QGroupBox("Subscriberi pentru topicul selectat")
        topicSubLayout = QVBoxLayout(topicSubBox)
        topicSubLayout.setContentsMargins(8, 16, 8, 8)
        self.listTopicSubscribers = QListWidget()
        topicSubLayout.addWidget(self.listTopicSubscribers)
        topicMsgBox = QGroupBox("Istoric mesaje pentru topicul selectat")
        topicMsgLayout = QVBoxLayout(topicMsgBox)
        topicMsgLayout.setContentsMargins(8, 16, 8, 8)
        self.tableTopicMessages = QTableWidget(0, 3)
        self.tableTopicMessages.setHorizontalHeaderLabels(["Timp", "Mesaj", "Sursă"])
        headerTopic = self.tableTopicMessages.horizontalHeader()
        headerTopic.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        headerTopic.setSectionResizeMode(1, QHeaderView.Stretch)
        headerTopic.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.tableTopicMessages.verticalHeader().setVisible(False)
        self.tableTopicMessages.setWordWrap(True)
        self.tableTopicMessages.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        topicMsgLayout.addWidget(self.tableTopicMessages)
        vSplitter.addWidget(topicSubBox)
        vSplitter.addWidget(topicMsgBox)
        vSplitter.setStretchFactor(0, 1)
        vSplitter.setStretchFactor(1, 2)
        vSplitter.setSizes([200, 400])
        rightLayout.addWidget(vSplitter)
        splitter.addWidget(leftWidget)
        splitter.addWidget(rightWidget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([350, 800])
        topicsLayout.addWidget(splitter, 1)
        
        #MESSAGES (QoS 1/2)

        self.pageMessages = QWidget()
        msgLayout = QVBoxLayout(self.pageMessages)
        msgLayout.setContentsMargins(16, 16, 16, 16)
        msgLayout.setSpacing(10)
        msgTitle = QLabel("Messages (QoS1 / QoS2)")
        msgTitle.setStyleSheet("font-size: 18pt;")
        msgLayout.addWidget(msgTitle)
        msgSplitter = QSplitter(Qt.Horizontal)
        msgSplitter.setHandleWidth(4)
        qos1Box = QGroupBox("QoS 1 - ultimele mesaje")
        qos1Layout = QVBoxLayout(qos1Box)
        qos1Layout.setContentsMargins(8, 16, 8, 8)
        self.listQos1 = QListWidget()
        qos1Layout.addWidget(self.listQos1)
        qos2Box = QGroupBox("QoS 2 - ultimele mesaje")
        qos2Layout = QVBoxLayout(qos2Box)
        qos2Layout.setContentsMargins(8, 16, 8, 8)
        self.listQos2 = QListWidget()
        qos2Layout.addWidget(self.listQos2)
        msgSplitter.addWidget(qos1Box)
        msgSplitter.addWidget(qos2Box)
        msgSplitter.setStretchFactor(0, 1)
        msgSplitter.setStretchFactor(1, 1)
        msgSplitter.setSizes([500, 500])
        msgSplitter.setSizes([500, 500])
        msgLayout.addWidget(msgSplitter, 1)

        # SESSIONS

        self.pageSessions = QWidget()
        sessLayout = QVBoxLayout(self.pageSessions)
        sessLayout.setContentsMargins(16, 16, 16, 16)
        sessLayout.setSpacing(10)
        
        sessTitle = QLabel("Sessions & History")
        sessTitle.setStyleSheet("font-size: 18pt;")
        sessLayout.addWidget(sessTitle)

        sessBox = QGroupBox("Active / Stored Sessions")
        sessBoxLayout = QVBoxLayout(sessBox)
        
        self.tableSessions = QTableWidget(0, 5)
        self.tableSessions.setHorizontalHeaderLabels(["Client ID", "Created At", "Last Active", "Subs", "Actions"])
        headerSess = self.tableSessions.horizontalHeader()
        headerSess.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        headerSess.setSectionResizeMode(1, QHeaderView.Stretch)
        headerSess.setSectionResizeMode(2, QHeaderView.Stretch)
        headerSess.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        headerSess.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.tableSessions.verticalHeader().setVisible(False)
        
        sessBoxLayout.addWidget(self.tableSessions)
        sessLayout.addWidget(sessBox)
        
        btnRefreshSess = QPushButton("Auto-refresh active (5s expiry)")
        btnRefreshSess.setEnabled(False) 
        btnRefreshSess.setStyleSheet("border: none; color: #888;")
        sessLayout.addWidget(btnRefreshSess)
        
        # INFO

        self.pageInfo = QWidget()
        infoLayout = QVBoxLayout(self.pageInfo)
        infoLayout.setContentsMargins(16, 16, 16, 16)
        infoLayout.setSpacing(10)
        infoTitle = QLabel("Info")
        infoTitle.setStyleSheet("font-size: 18pt;")
        infoLayout.addWidget(infoTitle)
        infoBox = QGroupBox("Default broker config")
        infoBoxLayout = QVBoxLayout(infoBox)
        infoBoxLayout.setContentsMargins(8, 16, 8, 8)
        self.defaultHost = QLineEdit("127.0.0.1")
        self.defaultPort = QLineEdit("1883")
        infoBoxLayout.addWidget(QLabel("Default host"))
        infoBoxLayout.addWidget(self.defaultHost)
        infoBoxLayout.addWidget(QLabel("Default port"))
        infoBoxLayout.addWidget(self.defaultPort)
        infoLayout.addWidget(infoBox)
        infoLayout.addStretch()
        

        # WIDGET

        self.pages.addWidget(self.pageDashboard)  
        self.pages.addWidget(self.pageTopics)           
        self.pages.addWidget(self.pageMessages)
        self.pages.addWidget(self.pageSessions)   
        self.pages.addWidget(self.pageInfo)       
        mainLayout.addWidget(self.sidebar)
        mainLayout.addWidget(self.pages)
        self.btnDashboard.clicked.connect(lambda: self.switchPage(0))
        self.btnTopics.clicked.connect(lambda: self.switchPage(1))
        self.btnMessages.clicked.connect(lambda: self.switchPage(2))
        self.btnSessions.clicked.connect(lambda: self.switchPage(3))
        self.btnInfo.clicked.connect(lambda: self.switchPage(4))
        self.updateNavIndicator(self.btnDashboard, animate=False)
        
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh_sessions)
        self.refresh_timer.start(2000)
    
    def refresh_sessions(self):
        if self.pages.currentIndex() != 3:
            return
            
        sessions = {}
        try:
             sessions = self.server_worker.server.handler.get_all_sessions()
        except Exception:
             return

        self.tableSessions.setRowCount(len(sessions))
        row = 0
        for cid, data in sessions.items():
            created = data.get('created_at', '-')
            last_active = data.get('last_active', '-')
            subs_count = len(data.get('subs', {}))
            
            self.tableSessions.setItem(row, 0, QTableWidgetItem(cid))
            self.tableSessions.setItem(row, 1, QTableWidgetItem(str(created)))
            self.tableSessions.setItem(row, 2, QTableWidgetItem(str(last_active)))
            self.tableSessions.setItem(row, 3, QTableWidgetItem(str(subs_count)))
            
            btnDelete = QPushButton("Delete")
            btnDelete.setStyleSheet("background-color: #aa1111; color: white; padding: 4px; border-radius: 4px;")
            btnDelete.clicked.connect(lambda ch, client_id=cid: self.delete_session_ui(client_id))
            self.tableSessions.setCellWidget(row, 4, btnDelete)
            
            row += 1

    def delete_session_ui(self, client_id):
        try:
             self.server_worker.server.handler.delete_session(client_id)
             self.refresh_sessions()
        except Exception as e:
             print(f"Error delete: {e}")
    
    def closeEvent(self, event):
        self.server_worker.stop()
        super().closeEvent(event)
    
    @pyqtSlot(dict)
    def process_packet(self, decoded):
        ptype = decoded.get('packet_type')
        client_id = decoded.get('client_id', 'unknown')
        src = f"{decoded.get('source_ip')}:{decoded.get('source_port')}"
        time_str = datetime.now().strftime("%H:%M:%S")
        
        if ptype == 1: # CONNECT
            clean_start = decoded.get('clean_start', True)
            
            if clean_start:
                 print(f"[UI] DEBUG: Clean Start for {client_id}, clearing old state.")
                 old_src = self.client_last_src.get(client_id)
                 if old_src:
                    print(f"[UI] DEBUG: Found old_src {old_src}, removing from subs.")
                    for topic, data in self.topics_data.items():
                        if old_src in data["subscribers"]:
                            data["subscribers"].discard(old_src)
            else:
                 print(f"[UI] DEBUG: Clean Start FALSE for {client_id}")
            
            self.client_last_src[client_id] = src
            
            if clean_start:
                for topic, data in self.topics_data.items():
                    if src in data["subscribers"]:
                         data["subscribers"].discard(src)
                
                self.total_subscriptions = sum(len(t["subscribers"]) for t in self.topics_data.values())
                self.lblSubsBig.setText(str(self.total_subscriptions))

                current_item = self.listTopics.currentItem()
                if current_item:
                    self.onTopicSelected(current_item)

        elif ptype == 10: # UNSUBSCRIBE
            topic_filters = decoded.get('topic_filters', [])
            for tf in topic_filters:
                if tf in self.topics_data:
                    if src in self.topics_data[tf]["subscribers"]:
                         self.topics_data[tf]["subscribers"].discard(src)
            
            self.total_subscriptions = sum(len(t["subscribers"]) for t in self.topics_data.values())
            self.lblSubsBig.setText(str(self.total_subscriptions))
            
            current_item = self.listTopics.currentItem()
            if current_item:
                self.onTopicSelected(current_item)

        if ptype == 3:
            topic = decoded.get('topic')
            payload = decoded.get('payload_text', '')
            qos = decoded.get('qos', 0)
            self.tableLastMessages.insertRow(0)
            self.tableLastMessages.setItem(0, 0, QTableWidgetItem(topic))
            self.tableLastMessages.setItem(0, 1, QTableWidgetItem(payload))
            self.tableLastMessages.setItem(0, 2, QTableWidgetItem(src))
            if self.tableLastMessages.rowCount() > 50:
                self.tableLastMessages.removeRow(50)
            if topic not in self.topics_data:
                self.topics_data[topic] = {"subscribers": set(), "messages": []}
                self.listTopics.addItem(topic)
                self.lblTopicsBig.setText(str(len(self.topics_data)))
            self.topics_data[topic]["messages"].append((time_str, payload, src))
            current_topic_item = self.listTopics.currentItem()
            if current_topic_item and current_topic_item.text() == topic:
                self.onTopicSelected(current_topic_item)
            msg_display = f"{topic} -> {payload} (src: {src})"
            if qos == 1:
                self.listQos1.insertItem(0, f"QoS1 - {msg_display}")
            elif qos == 2:
                self.listQos2.insertItem(0, f"QoS2 - {msg_display}")
        elif ptype == 8:
            subscriptions = decoded.get('subscriptions', [])
            for sub in subscriptions:
                topic_filter = sub.get('topic_filter')
                
                if topic_filter not in self.topics_data:
                     self.topics_data[topic_filter] = {"subscribers": set(), "messages": []}
                     self.listTopics.addItem(topic_filter)
                     self.lblTopicsBig.setText(str(len(self.topics_data)))
                
                if src not in self.topics_data[topic_filter]["subscribers"]:
                    self.topics_data[topic_filter]["subscribers"].add(src) 
                    self.total_subscriptions = sum(len(t["subscribers"]) for t in self.topics_data.values())
                    self.lblSubsBig.setText(str(self.total_subscriptions))
    
    @pyqtSlot(bool, str)
    def process_connection(self, connected, src):
        if connected:
            self.active_connections += 1
        else:
            if self.active_connections > 0:
                self.active_connections -= 1
            
            for topic, data in self.topics_data.items():
                if src in data["subscribers"]:
                    data["subscribers"].discard(src)
            
            self.total_subscriptions = sum(len(t["subscribers"]) for t in self.topics_data.values())
            self.lblSubsBig.setText(str(self.total_subscriptions))
            
            current_item = self.listTopics.currentItem()
            if current_item:
                self.onTopicSelected(current_item)

        self.lblConnBig.setText(str(self.active_connections))
    
    def onTopicSelected(self, item):
        topic_name = item.text()
        self.listTopicSubscribers.clear()
        self.tableTopicMessages.setRowCount(0)
        if topic_name not in self.topics_data:
            return
        subs = list(self.topics_data[topic_name]["subscribers"])
        msgs = self.topics_data[topic_name]["messages"]
        self.listTopicSubscribers.addItems(subs)
        self.tableTopicMessages.setRowCount(len(msgs))
        for row, (t, msg, src) in enumerate(msgs):
            self.tableTopicMessages.setItem(row, 0, QTableWidgetItem(t))
            self.tableTopicMessages.setItem(row, 1, QTableWidgetItem(msg))
            self.tableTopicMessages.setItem(row, 2, QTableWidgetItem(src))
    
    def switchPage(self, index: int):
        self.pages.setCurrentIndex(index)
        for i, btn in enumerate(self.navButtons):
            btn.setChecked(i == index)
        currentBtn = self.navButtons[index]
        self.updateNavIndicator(currentBtn)
        widget = self.pages.currentWidget()
        effect = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(effect)
        anim = QPropertyAnimation(effect, b"opacity", self)
        anim.setDuration(250)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.InOutQuad)
        anim.start()
        self.fadeAnim = anim
    
    def updateNavIndicator(self, btn: QPushButton, animate=True):
        pos = btn.mapTo(self.sidebar, QPoint(0, 0))
        rect = QRect(6, pos.y(), 4, btn.height())
        if not animate:
            self.navIndicator.setGeometry(rect)
            return
        anim = QPropertyAnimation(self.navIndicator, b"geometry", self)
        anim.setDuration(200)
        anim.setStartValue(self.navIndicator.geometry())
        anim.setEndValue(rect)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
        self.navAnim = anim

    #CULORI INTERFATA

dark_style = """
    QWidget {
        background-color: #121212;
        color: #e0e0e0;
        font-family: Segoe UI, Roboto, Arial;
        font-size: 11pt;
    }
    #Sidebar {
        background-color: #181818;
        border-right: 1px solid #2b2b2b;
    }
    #AppTitle {
        font-size: 20pt;
        font-weight: bold;
    }
    #SidebarFooter {
        font-size: 9pt;
        color: #aaaaaa;
    }
    #NavButton {
        text-align: left;
        padding: 8px 10px;
        border-radius: 6px;
        background-color: transparent;
        border: none;
        font-size: 12pt;
    }
    #NavButton:hover {
        background-color: #262626;
    }
    #NavButton:checked {
        background-color: #1f6feb;
        color: white;
    }
    #NavIndicator {
        background-color: #1f6feb;
        border-radius: 2px;
    }
    QGroupBox {
        border: 1px solid #303030;
        border-radius: 6px;
        margin-top: 8px;
        padding: 8px;
        background-color: #181818;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 4px;
        color: #cccccc;
        font-size: 11pt;
    }
    QListWidget {
        background-color: #151515;
        border: 1px solid #303030;
        border-radius: 6px;
        padding: 4px;
    }
    QLineEdit {
        background-color: #202020;
        border: 1px solid #3a3a3a;
        border-radius: 6px;
        padding: 4px 6px;
        color: #f0f0f0;
    }
    QLineEdit:focus {
        border: 1px solid #3d6eea;
    }
    QTextEdit {
        background-color: #151515;
        border: 1px solid #303030;
        border-radius: 6px;
        padding: 4px;
    }
    QHeaderView::section {
        background-color: #1e1e1e;
        color: #cccccc;
        padding: 6px;
        border: 1px solid #303030;
        font-weight: bold;
    }
    QTableWidget {
        background-color: #151515;
        alternate-background-color: #1a1a1a;
        selection-background-color: #3d6eea;
        selection-color: white;
        gridline-color: #303030;
        border: 1px solid #303030;
        border-radius: 6px;
    }
    QSplitter::handle {
        background-color: #202020;
    }
    QScrollBar:vertical {
        background: #151515;
        width: 10px;
    }
    QScrollBar::handle:vertical {
        background: #505050;
        min-height: 20px;
        border-radius: 4px;
    }
    QScrollBar::handle:vertical:hover {
        background: #606060;
    }
    /* ============================
       DASHBOARD CARDS
       ============================ */
    #CardConn {
        background-color: #5c1111;   
        border-radius: 12px;
        border: none;
    }
    #CardConn:hover {
        background-color: #7a1717;
    }
    #CardTopics {
        background-color: #0a2a66;   
        border-radius: 12px;
        border: none;
    }
    #CardTopics:hover {
        background-color: #0d3b8a;
    }
    #CardSubs {
        background-color: #3c1c69;   /* mov închis */
        border-radius: 12px;
        border: none;
    }
    #CardSubs:hover {
        background-color: #502080;
    }
    #CardConn QLabel,
    #CardTopics QLabel,
    #CardSubs QLabel {
        background: transparent;
        border: none;
    }
"""
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(dark_style)
    ui = MQTTInterface()
    ui.show()
    sys.exit(app.exec_())
