import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  StyleSheet, View, Text, TextInput, TouchableOpacity,
  FlatList, KeyboardAvoidingView, Platform, Animated,
  Dimensions, StatusBar, Vibration, ScrollView,
  ActivityIndicator, Modal,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';

const { width, height } = Dimensions.get('window');

// ── CONFIG — Change to your PC's LAN IP ──
const DEFAULT_SERVER = '10.146.150.37';
const DEFAULT_PORT = '8765';

export default function App() {
  const [serverIP, setServerIP] = useState(DEFAULT_SERVER);
  const [serverPort, setServerPort] = useState(DEFAULT_PORT);
  const [connected, setConnected] = useState(false);
  const [connecting, setConnecting] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [showSettings, setShowSettings] = useState(false);
  const [currentMode, setCurrentMode] = useState('Friendly JARVIS');

  const wsRef = useRef(null);
  const flatListRef = useRef(null);
  const pulseAnim = useRef(new Animated.Value(1)).current;
  const fadeAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    if (connected) {
      Animated.loop(
        Animated.sequence([
          Animated.timing(pulseAnim, { toValue: 1.4, duration: 1000, useNativeDriver: true }),
          Animated.timing(pulseAnim, { toValue: 1, duration: 1000, useNativeDriver: true }),
        ])
      ).start();
    }
  }, [connected]);

  useEffect(() => {
    Animated.timing(fadeAnim, { toValue: 1, duration: 600, useNativeDriver: true }).start();
  }, []);

  const connectToServer = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setConnecting(true);

    const wsUrl = 'ws://' + serverIP.trim() + ':' + serverPort.trim() + '/ws';
    addSystemMessage('Connecting to ' + wsUrl + '...');

    try {
      const ws = new WebSocket(wsUrl);

      // Connection timeout — 8 seconds
      const timeout = setTimeout(() => {
        if (!connected) {
          ws.close();
          setConnecting(false);
          addSystemMessage('Timeout — server not responding. Check IP: ' + serverIP);
        }
      }, 8000);

      ws.onopen = () => {
        clearTimeout(timeout);
        setConnected(true);
        setConnecting(false);
        Vibration.vibrate(100);
        addSystemMessage('Connected to JARVIS!');
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === 'welcome') addSystemMessage(data.message);
          else if (data.type === 'response') addMessage('jarvis', data.response);
          else if (data.type === 'status') setCurrentMode(data.mode || 'Friendly JARVIS');
          else if (data.type === 'notification') addSystemMessage(data.message);
          else if (data.type === 'pong') {} // ignore
        } catch (e) {}
      };

      ws.onerror = (e) => {
        clearTimeout(timeout);
        setConnecting(false);
        addSystemMessage('Connection error: ' + (e.message || 'WebSocket failed') + ' — URL: ' + wsUrl);
      };

      ws.onclose = (e) => {
        clearTimeout(timeout);
        setConnected(false);
        setConnecting(false);
        addSystemMessage('Disconnected (code: ' + (e.code || '?') + ')');
      };

      wsRef.current = ws;
    } catch (e) {
      setConnecting(false);
      addSystemMessage('Error: ' + e.message);
    }
  }, [serverIP, serverPort]);

  const disconnect = () => {
    if (wsRef.current) { wsRef.current.close(); wsRef.current = null; }
    setConnected(false);
  };

  const sendCommand = () => {
    const text = inputText.trim();
    if (!text || !connected) return;
    addMessage('user', text);
    setInputText('');
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'command', text: text }));
    }
  };

  const sendQuickCommand = (cmd) => {
    if (!connected) return;
    addMessage('user', cmd);
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'command', text: cmd }));
    }
  };

  const addMessage = (sender, text) => {
    setMessages(prev => [...prev, {
      id: Date.now().toString() + Math.random(),
      sender, text,
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    }]);
  };

  const addSystemMessage = (text) => {
    setMessages(prev => [...prev, {
      id: Date.now().toString() + Math.random(),
      sender: 'system', text,
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    }]);
  };

  useEffect(() => {
    if (flatListRef.current && messages.length > 0) {
      setTimeout(() => flatListRef.current?.scrollToEnd({ animated: true }), 100);
    }
  }, [messages]);

  const renderMessage = ({ item }) => {
    if (item.sender === 'system') {
      return (
        <View style={s.sysMsg}>
          <Text style={s.sysMsgText}>{item.text}</Text>
        </View>
      );
    }
    const isUser = item.sender === 'user';
    return (
      <View style={[s.msgRow, isUser && s.msgRowUser]}>
        <View style={[s.bubble, isUser ? s.userBubble : s.jBubble]}>
          {!isUser && (
            <View style={s.jLabel}>
              <Ionicons name="hardware-chip" size={11} color="#00d4ff" />
              <Text style={s.jLabelText}>JARVIS</Text>
            </View>
          )}
          <Text style={[s.msgText, isUser && { color: '#e0e0e0' }]}>{item.text}</Text>
          <Text style={s.msgTime}>{item.time}</Text>
        </View>
      </View>
    );
  };

  const quickCmds = [
    { l: '\u{1F552} Time', c: 'kya time hua?' },
    { l: '\u{1F50B} Battery', c: 'battery status' },
    { l: '\u{1F4CA} System', c: 'system status' },
    { l: '\u{1F3B5} Music', c: 'play music' },
    { l: '\u{1F4F8} Screenshot', c: 'take a screenshot' },
    { l: '\u{1F507} Mute', c: 'mute the system' },
    { l: '\u{1F4C5} Meetings', c: 'meetings dikhaao' },
    { l: '\u{1F4A1} Status', c: 'multimodal status' },
  ];

  return (
    <Animated.View style={[s.container, { opacity: fadeAnim }]}>
      <StatusBar barStyle="light-content" backgroundColor="#0a0f1a" />

      {/* Header */}
      <View style={s.header}>
        <View style={s.headerLeft}>
          <Animated.View style={[
            s.dot, connected && s.dotOn,
            { transform: [{ scale: connected ? pulseAnim : 1 }] }
          ]} />
          <View>
            <Text style={s.title}>JARVIS</Text>
            <Text style={s.subtitle}>{connected ? currentMode : 'Disconnected'}</Text>
          </View>
        </View>
        <View style={s.headerRight}>
          <TouchableOpacity onPress={() => setShowSettings(true)} style={s.hBtn}>
            <Ionicons name="settings-outline" size={22} color="#555" />
          </TouchableOpacity>
          <TouchableOpacity
            onPress={connected ? disconnect : connectToServer}
            style={[s.connBtn, connected && { borderColor: '#00d4ff44' }]}
          >
            {connecting ? (
              <ActivityIndicator size="small" color="#00d4ff" />
            ) : (
              <Ionicons name={connected ? 'radio' : 'radio-outline'} size={18}
                color={connected ? '#00d4ff' : '#888'} />
            )}
          </TouchableOpacity>
        </View>
      </View>

      {/* Chat */}
      <FlatList
        ref={flatListRef}
        data={messages}
        renderItem={renderMessage}
        keyExtractor={item => item.id}
        style={s.chat}
        contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 10 }}
        ListEmptyComponent={
          <View style={s.empty}>
            <Ionicons name="hardware-chip-outline" size={70} color="#1a2744" />
            <Text style={s.emptyTitle}>JARVIS Companion</Text>
            <Text style={s.emptyText}>
              {connected ? 'Connected! Type or use quick commands.' : 'Tap the connect button above.'}
            </Text>
            {!connected && (
              <TouchableOpacity style={s.bigBtn} onPress={() => setShowSettings(true)}>
                <Text style={s.bigBtnText}>Configure & Connect</Text>
              </TouchableOpacity>
            )}
          </View>
        }
      />

      {/* Quick Commands */}
      {connected && (
        <ScrollView horizontal showsHorizontalScrollIndicator={false}
          style={s.quickBar} contentContainerStyle={{ paddingHorizontal: 12, alignItems: 'center', paddingVertical: 8 }}>
          {quickCmds.map((q, i) => (
            <TouchableOpacity key={i} style={s.chip} onPress={() => sendQuickCommand(q.c)}>
              <Text style={s.chipText}>{q.l}</Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
      )}

      {/* Input */}
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={s.inputArea}>
        <View style={s.inputRow}>
          <TextInput
            style={s.input}
            value={inputText}
            onChangeText={setInputText}
            placeholder={connected ? 'Type a command...' : 'Connect first...'}
            placeholderTextColor="#444"
            editable={connected}
            onSubmitEditing={sendCommand}
            returnKeyType="send"
          />
          <TouchableOpacity
            style={[s.sendBtn, (!connected || !inputText.trim()) && { opacity: 0.3 }]}
            onPress={sendCommand}
            disabled={!connected || !inputText.trim()}
          >
            <Ionicons name="send" size={20} color={connected && inputText.trim() ? '#00d4ff' : '#333'} />
          </TouchableOpacity>
        </View>
      </KeyboardAvoidingView>

      {/* Settings Modal */}
      <Modal visible={showSettings} animationType="slide" transparent>
        <View style={s.modalOverlay}>
          <View style={s.modalBox}>
            <Text style={s.modalTitle}>Connection Settings</Text>
            <Text style={s.label}>Server IP Address</Text>
            <TextInput style={s.sInput} value={serverIP} onChangeText={setServerIP}
              placeholder="192.168.1.100" placeholderTextColor="#555" />
            <Text style={s.label}>Port</Text>
            <TextInput style={s.sInput} value={serverPort} onChangeText={setServerPort}
              placeholder="8765" placeholderTextColor="#555" keyboardType="numeric" />
            <Text style={s.hint}>Find PC IP: run ipconfig in terminal{'\n'}Look for IPv4 Address</Text>
            <View style={s.modalBtns}>
              <TouchableOpacity style={[s.mBtn, { backgroundColor: '#1a2744' }]}
                onPress={() => setShowSettings(false)}>
                <Text style={s.mBtnText}>Cancel</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[s.mBtn, { backgroundColor: '#00d4ff' }]}
                onPress={() => { setShowSettings(false); connectToServer(); }}>
                <Text style={[s.mBtnText, { color: '#000' }]}>Connect</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>
    </Animated.View>
  );
}

const s = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#0a0f1a' },

  header: {
    flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center',
    paddingHorizontal: 20, paddingTop: Platform.OS === 'android' ? 48 : 56, paddingBottom: 14,
    borderBottomWidth: 1, borderBottomColor: '#152035',
  },
  headerLeft: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  headerRight: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  dot: { width: 12, height: 12, borderRadius: 6, backgroundColor: '#333' },
  dotOn: { backgroundColor: '#00d4ff' },
  title: { fontSize: 22, fontWeight: '800', color: '#fff', letterSpacing: 2 },
  subtitle: { fontSize: 11, color: '#556', marginTop: 2 },
  hBtn: { padding: 8 },
  connBtn: {
    backgroundColor: '#152035', paddingHorizontal: 14, paddingVertical: 8,
    borderRadius: 20, borderWidth: 1, borderColor: '#1e3050',
  },

  chat: { flex: 1 },
  empty: { alignItems: 'center', justifyContent: 'center', paddingTop: height * 0.18 },
  emptyTitle: { fontSize: 26, fontWeight: '800', color: '#152035', marginTop: 14, letterSpacing: 3 },
  emptyText: { fontSize: 13, color: '#445', textAlign: 'center', marginTop: 8, maxWidth: 260 },
  bigBtn: { marginTop: 28, backgroundColor: '#00d4ff', paddingHorizontal: 28, paddingVertical: 14, borderRadius: 28 },
  bigBtnText: { color: '#000', fontSize: 15, fontWeight: '700' },

  msgRow: { marginVertical: 3, flexDirection: 'row' },
  msgRowUser: { justifyContent: 'flex-end' },
  bubble: { maxWidth: '80%', paddingHorizontal: 14, paddingVertical: 10, borderRadius: 18 },
  userBubble: { backgroundColor: '#0c2a4a', borderBottomRightRadius: 4, borderWidth: 1, borderColor: '#1a4070' },
  jBubble: { backgroundColor: '#152035', borderBottomLeftRadius: 4, borderWidth: 1, borderColor: '#1e3050' },
  jLabel: { flexDirection: 'row', alignItems: 'center', gap: 4, marginBottom: 4 },
  jLabelText: { fontSize: 10, color: '#00d4ff', fontWeight: '700', letterSpacing: 1 },
  msgText: { color: '#bbc', fontSize: 14, lineHeight: 20 },
  msgTime: { fontSize: 9, color: '#334', marginTop: 4, textAlign: 'right' },
  sysMsg: { alignItems: 'center', marginVertical: 8 },
  sysMsgText: { fontSize: 11, color: '#445', fontStyle: 'italic' },

  quickBar: { maxHeight: 48, borderTopWidth: 1, borderTopColor: '#152035' },
  chip: {
    backgroundColor: '#152035', paddingHorizontal: 14, paddingVertical: 7,
    borderRadius: 18, marginHorizontal: 4, borderWidth: 1, borderColor: '#1e3050',
  },
  chipText: { color: '#778', fontSize: 12, fontWeight: '600' },

  inputArea: {
    borderTopWidth: 1, borderTopColor: '#152035',
    paddingHorizontal: 16, paddingVertical: 10,
    paddingBottom: Platform.OS === 'ios' ? 28 : 10,
  },
  inputRow: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  input: {
    flex: 1, backgroundColor: '#0d1525', borderRadius: 22, paddingHorizontal: 18,
    paddingVertical: 11, color: '#fff', fontSize: 14, borderWidth: 1, borderColor: '#152035',
  },
  sendBtn: { padding: 10 },

  modalOverlay: { flex: 1, backgroundColor: 'rgba(0,0,0,0.85)', justifyContent: 'center', alignItems: 'center' },
  modalBox: {
    backgroundColor: '#0d1525', borderRadius: 20, padding: 24,
    width: width * 0.85, borderWidth: 1, borderColor: '#152035',
  },
  modalTitle: { fontSize: 18, fontWeight: '800', color: '#fff', marginBottom: 18, textAlign: 'center' },
  label: { fontSize: 12, color: '#667', marginBottom: 6, marginTop: 12 },
  sInput: {
    backgroundColor: '#0a0f1a', borderRadius: 12, paddingHorizontal: 16, paddingVertical: 12,
    color: '#fff', fontSize: 15, borderWidth: 1, borderColor: '#152035',
  },
  hint: { fontSize: 11, color: '#445', marginTop: 14, textAlign: 'center', lineHeight: 16 },
  modalBtns: { flexDirection: 'row', gap: 12, marginTop: 22 },
  mBtn: { flex: 1, paddingVertical: 13, borderRadius: 12, alignItems: 'center' },
  mBtnText: { fontSize: 14, fontWeight: '700', color: '#bbc' },
});
