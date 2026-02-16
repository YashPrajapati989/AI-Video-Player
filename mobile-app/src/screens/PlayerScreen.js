import React, { useState, useEffect, useRef } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ActivityIndicator, Dimensions, Modal, ScrollView, Switch, StatusBar } from 'react-native';
import Video from 'react-native-video';
import Orientation from 'react-native-orientation-locker';
import { Settings, X, Check, RefreshCcw } from 'lucide-react-native';
import { startProcessing, getStatus, getDownloadUrl } from '../services/api';
import PlayerControls from '../components/PlayerControls';

const { width: SCREEN_WIDTH, height: SCREEN_HEIGHT } = Dimensions.get('window');

const PlayerScreen = ({ route, navigation }) => {
    const { taskId, originalVideo } = route.params;

    // Video State
    const [status, setStatus] = useState('Uploaded');
    const [progress, setProgress] = useState(0);
    const [processedVideoUrl, setProcessedVideoUrl] = useState(null);
    const [isPlaying, setIsPlaying] = useState(true);
    const [isProcessing, setIsProcessing] = useState(false);
    const [currentTime, setCurrentTime] = useState(0);
    const [duration, setDuration] = useState(0);
    const [isMuted, setIsMuted] = useState(false);
    const [showControls, setShowControls] = useState(true);

    // AI Feature State
    const [aiDubbing, setAiDubbing] = useState(false);
    const [subtitlesEnabled, setSubtitlesEnabled] = useState(false);
    const [dubbingLanguage, setDubbingLanguage] = useState('hindi');
    const [subtitleLanguage, setSubtitleLanguage] = useState('english');
    const [subtitles, setSubtitles] = useState([]);
    const [currentSubtitle, setCurrentSubtitle] = useState('');
    const [subtitleUrl, setSubtitleUrl] = useState(null);
    const [selectedResolution, setSelectedResolution] = useState('720p');
    const [isSettingsOpen, setIsSettingsOpen] = useState(false);

    const videoRef = useRef(null);

    useEffect(() => {
        // Handle status polling
        const interval = setInterval(async () => {
            if (isProcessing) {
                try {
                    const data = await getStatus(taskId);
                    setStatus(data.status);
                    setProgress(data.progress || 0);

                    if (data.status === 'Completed') {
                        const videoUrl = getDownloadUrl(data.output_url.split('/').pop());
                        setProcessedVideoUrl(`${videoUrl}?t=${Date.now()}`);
                        if (data.subtitle_url) {
                            const url = getDownloadUrl(data.subtitle_url.split('/').pop());
                            setSubtitleUrl(url);
                            fetchSubtitles(url);
                        }
                        setIsProcessing(false);
                        setProgress(100);
                        clearInterval(interval);
                    } else if (data.status === 'Failed') {
                        setIsProcessing(false);
                        alert(`Processing Failed: ${data.error || 'Unknown error'}`);
                        clearInterval(interval);
                    }
                } catch (err) {
                    console.error('Status check error:', err);
                }
            }
        }, 3000);

        return () => {
            clearInterval(interval);
            Orientation.unlockAllOrientations();
        };
    }, [isProcessing, taskId]);

    const fetchSubtitles = async (url) => {
        try {
            const response = await fetch(url);
            const text = await response.text();
            parseSRT(text);
        } catch (err) {
            console.error('Failed to fetch subtitles:', err);
        }
    };

    const parseSRT = (data) => {
        if (!data) return;
        // More robust regex to handle different line endings and potential spaces
        const regex = /(\d+)\r?\n(\d{2}:\d{2}:\d{2}[,\.]\d{3}) --> (\d{2}:\d{2}:\d{2}[,\.]\d{3})\r?\n([\s\S]*?)(?=\r?\n\r?\n|\r?\n$|$)/g;
        let match;
        const parsed = [];

        const timeToSeconds = (timeStr) => {
            const parts = timeStr.replace(',', '.').split(':');
            const h = parseFloat(parts[0]);
            const m = parseFloat(parts[1]);
            const s = parseFloat(parts[2]);
            return h * 3600 + m * 60 + s;
        };

        while ((match = regex.exec(data)) !== null) {
            if (match[2] && match[3]) {
                parsed.push({
                    start: timeToSeconds(match[2]),
                    end: timeToSeconds(match[3]),
                    text: match[4] ? match[4].replace(/\r?\n/g, ' ').trim() : '',
                });
            }
        }
        console.log(`>>> Parsed ${parsed.length} subtitles`);
        setSubtitles(parsed);
    };

    const handleStartProcessing = async () => {
        try {
            setIsProcessing(true);
            setStatus('Starting...');
            const langMap = { english: 'en', hindi: 'hi', marathi: 'mr' };
            await startProcessing(taskId, langMap[dubbingLanguage], langMap[subtitleLanguage]);
        } catch (err) {
            console.error('Failed to start processing:', err);
            setIsProcessing(false);
            alert(`Failed to start AI processing: ${err.message}`);
        }
    };

    const togglePlay = () => {
        if (!isPlaying && currentTime >= duration - 0.5) {
            handleSeek(0);
        }
        setIsPlaying(!isPlaying);
    };

    const onProgress = (data) => {
        setCurrentTime(data.currentTime);

        if (subtitlesEnabled && subtitles.length > 0) {
            const current = subtitles.find(s => data.currentTime >= s.start && data.currentTime <= s.end);
            setCurrentSubtitle(current ? current.text : '');
        }
    };

    const onLoad = (data) => {
        setDuration(data.duration);
    };

    const handleSeek = (time) => {
        videoRef.current.seek(time);
        setCurrentTime(time);
    };

    const handleToggleRotation = () => {
        Orientation.getOrientation((orientation) => {
            if (orientation.includes('LANDSCAPE')) {
                Orientation.lockToPortrait();
            } else {
                Orientation.lockToLandscape();
            }
        });
    };

    const handleDownload = () => {
        if (processedVideoUrl) {
            import('react-native').then(({ Linking }) => {
                Linking.openURL(processedVideoUrl);
            });
        }
    };

    const resetControlsTimer = () => {
        // Removed auto-hide logic
    };

    const renderSettingsModal = () => (
        <Modal
            visible={isSettingsOpen}
            transparent={true}
            animationType="slide"
            onRequestClose={() => setIsSettingsOpen(false)}
        >
            <View style={styles.modalOverlay}>
                <View style={styles.modalContent}>
                    <View style={styles.modalHeader}>
                        <Text style={styles.modalTitle}>AI Video Settings</Text>
                        <TouchableOpacity onPress={() => setIsSettingsOpen(false)}>
                            <X color="#94a3b8" size={24} />
                        </TouchableOpacity>
                    </View>

                    <ScrollView showsVerticalScrollIndicator={false}>
                        {/* AI Dubbing Toggle */}
                        <View style={styles.settingItem}>
                            <View>
                                <Text style={styles.settingLabel}>AI Dubbing</Text>
                                <Text style={styles.settingDescription}>Overlay high-quality AI voiceover</Text>
                            </View>
                            <Switch
                                value={aiDubbing}
                                onValueChange={(val) => {
                                    setAiDubbing(val);
                                    if (val && status === 'Uploaded') handleStartProcessing();
                                }}
                                trackColor={{ false: '#334155', true: '#38bdf8' }}
                                thumbColor={aiDubbing ? '#f8fafc' : '#94a3b8'}
                            />
                        </View>

                        {/* Subtitles Toggle */}
                        <View style={styles.settingItem}>
                            <View>
                                <Text style={styles.settingLabel}>AI Subtitles</Text>
                                <Text style={styles.settingDescription}>Show auto-generated captions</Text>
                            </View>
                            <Switch
                                value={subtitlesEnabled}
                                onValueChange={setSubtitlesEnabled}
                                trackColor={{ false: '#334155', true: '#38bdf8' }}
                                thumbColor={subtitlesEnabled ? '#f8fafc' : '#94a3b8'}
                            />
                        </View>

                        {/* Dubbing Language Selection */}
                        <Text style={styles.sectionTitle}>Dubbing Language</Text>
                        <View style={styles.optionGrid}>
                            {['english', 'hindi', 'marathi'].map((lang) => (
                                <TouchableOpacity
                                    key={`dub-${lang}`}
                                    style={[styles.optionButton, dubbingLanguage === lang && styles.optionButtonActive]}
                                    onPress={() => setDubbingLanguage(lang)}
                                >
                                    <Text style={[styles.optionText, dubbingLanguage === lang && styles.optionTextActive]}>
                                        {lang.charAt(0).toUpperCase() + lang.slice(1)}
                                    </Text>
                                    {dubbingLanguage === lang && <Check color="#38bdf8" size={16} />}
                                </TouchableOpacity>
                            ))}
                        </View>

                        {/* Subtitle Language Selection */}
                        <Text style={styles.sectionTitle}>Subtitle Language</Text>
                        <View style={styles.optionGrid}>
                            {['english', 'hindi', 'marathi'].map((lang) => (
                                <TouchableOpacity
                                    key={`sub-${lang}`}
                                    style={[styles.optionButton, subtitleLanguage === lang && styles.optionButtonActive]}
                                    onPress={() => setSubtitleLanguage(lang)}
                                >
                                    <Text style={[styles.optionText, subtitleLanguage === lang && styles.optionTextActive]}>
                                        {lang.charAt(0).toUpperCase() + lang.slice(1)}
                                    </Text>
                                    {subtitleLanguage === lang && <Check color="#38bdf8" size={16} />}
                                </TouchableOpacity>
                            ))}
                        </View>

                        {/* Resolution / Upscaling Selection */}
                        <Text style={styles.sectionTitle}>AI Upscaling & Resolution</Text>
                        <View style={styles.optionGrid}>
                            {['360p', '480p', '720p', '1080p (AI)'].map((res) => (
                                <TouchableOpacity
                                    key={res}
                                    style={[styles.optionButton, selectedResolution === res && styles.optionButtonActive]}
                                    onPress={() => setSelectedResolution(res)}
                                >
                                    <Text style={[styles.optionText, selectedResolution === res && styles.optionTextActive]}>
                                        {res}
                                    </Text>
                                    {selectedResolution === res && <Check color="#38bdf8" size={16} />}
                                </TouchableOpacity>
                            ))}
                        </View>
                    </ScrollView>

                    <TouchableOpacity
                        style={styles.applyButton}
                        onPress={() => setIsSettingsOpen(false)}
                    >
                        <Text style={styles.applyButtonText}>Close</Text>
                    </TouchableOpacity>
                </View>
            </View>
        </Modal>
    );

    return (
        <View style={styles.container}>
            <StatusBar barStyle="light-content" backgroundColor="#000" />

            <View
                style={styles.playerWrapper}
            >
                <Video
                    ref={videoRef}
                    source={{ uri: (aiDubbing && processedVideoUrl) ? processedVideoUrl : originalVideo }}
                    style={styles.video}
                    paused={!isPlaying}
                    resizeMode="contain"
                    onProgress={onProgress}
                    onLoad={onLoad}
                    onEnd={() => {
                        setIsPlaying(false);
                        setCurrentTime(duration);
                    }}
                    muted={isMuted}
                />

                {(aiDubbing && processedVideoUrl) && (
                    <View style={styles.aiBadge}>
                        <RefreshCcw color="#38bdf8" size={12} />
                        <Text style={styles.aiBadgeText}>AI ENHANCED</Text>
                    </View>
                )}

                {isProcessing && (
                    <View style={styles.processingOverlay}>
                        <ActivityIndicator size="large" color="#38bdf8" style={{ marginBottom: 15 }} />
                        <Text style={styles.processingTitle}>AI Processing</Text>
                        <Text style={styles.processingText}>{status}</Text>
                        <Text style={styles.progressPercent}>{progress}%</Text>

                        <View style={styles.progressBarBg}>
                            <View style={[styles.progressBarFill, { width: `${progress}%` }]} />
                        </View>
                    </View>
                )}

                <PlayerControls
                    playing={isPlaying}
                    onPlayPause={togglePlay}
                    currentTime={currentTime}
                    duration={duration}
                    onSeek={handleSeek}
                    onSkipBack={() => handleSeek(Math.max(0, currentTime - 10))}
                    onSkipForward={() => handleSeek(Math.min(duration, currentTime + 10))}
                    onToggleMute={() => setIsMuted(!isMuted)}
                    isMuted={isMuted}
                    onOpenSettings={() => setIsSettingsOpen(true)}
                    onToggleRotation={handleToggleRotation}
                    currentResolution={selectedResolution}
                    currentLanguage={dubbingLanguage === 'english' ? 'ENG' : (dubbingLanguage === 'hindi' ? 'HIN' : 'MAR')}
                    showControls={showControls}
                    onDownload={handleDownload}
                    isProcessed={!!(aiDubbing && processedVideoUrl)}
                />
            </View>

            {subtitlesEnabled && currentSubtitle !== '' && (
                <View style={styles.subtitleContainer}>
                    <Text style={styles.subtitleText}>
                        {currentSubtitle}
                    </Text>
                </View>
            )}

            {renderSettingsModal()}
        </View>
    );
};

const styles = StyleSheet.create({
    container: { flex: 1, backgroundColor: '#000' },
    playerWrapper: { flex: 1, justifyContent: 'center' },
    video: { width: '100%', height: '100%' },
    processingOverlay: {
        ...StyleSheet.absoluteFillObject,
        backgroundColor: 'rgba(15, 23, 42, 0.8)',
        justifyContent: 'center',
        alignItems: 'center',
    },
    processingText: {
        color: '#f8fafc',
        marginTop: 5,
        fontSize: 14,
        fontWeight: '400',
    },
    processingTitle: {
        color: '#38bdf8',
        fontSize: 20,
        fontWeight: 'bold',
        marginBottom: 5,
    },
    progressPercent: {
        color: '#f8fafc',
        fontSize: 32,
        fontWeight: 'bold',
        marginTop: 20,
        marginBottom: 10,
    },
    progressBarBg: {
        width: '80%',
        height: 8,
        backgroundColor: '#334155',
        borderRadius: 4,
        overflow: 'hidden',
    },
    progressBarFill: {
        height: '100%',
        backgroundColor: '#38bdf8',
        borderRadius: 4,
    },
    aiBadge: {
        position: 'absolute',
        top: 20,
        right: 20,
        backgroundColor: 'rgba(15, 23, 42, 0.7)',
        paddingHorizontal: 10,
        paddingVertical: 5,
        borderRadius: 20,
        flexDirection: 'row',
        alignItems: 'center',
        gap: 5,
        borderWidth: 1,
        borderColor: 'rgba(56, 189, 248, 0.5)',
    },
    aiBadgeText: {
        color: '#38bdf8',
        fontSize: 10,
        fontWeight: 'bold',
        letterSpacing: 1,
    },
    subtitleContainer: {
        position: 'absolute',
        bottom: 160, // Moved higher to avoid overlapping with controls
        left: 0,
        right: 0,
        alignItems: 'center',
        paddingHorizontal: 20,
    },
    subtitleText: {
        color: '#ffffff',
        fontSize: 14, // Smaller font
        backgroundColor: 'rgba(0, 0, 0, 0.7)',
        paddingHorizontal: 10,
        paddingVertical: 4,
        borderRadius: 6,
        textAlign: 'center',
    },
    // Modal Styles
    modalOverlay: {
        flex: 1,
        backgroundColor: 'rgba(0, 0, 0, 0.5)',
        justifyContent: 'flex-end',
    },
    modalContent: {
        backgroundColor: '#1e293b', // Slate 800
        borderTopLeftRadius: 30,
        borderTopRightRadius: 30,
        padding: 24,
        maxHeight: SCREEN_HEIGHT * 0.7,
    },
    modalHeader: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: 24,
    },
    modalTitle: {
        color: '#f8fafc',
        fontSize: 20,
        fontWeight: 'bold',
    },
    sectionTitle: {
        color: '#94a3b8',
        fontSize: 12,
        fontWeight: 'bold',
        textTransform: 'uppercase',
        letterSpacing: 1,
        marginTop: 20,
        marginBottom: 12,
    },
    settingItem: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: 20,
    },
    settingLabel: {
        color: '#f1f5f9',
        fontSize: 16,
        fontWeight: '600',
    },
    settingDescription: {
        color: '#64748b',
        fontSize: 13,
        marginTop: 2,
    },
    optionGrid: {
        flexDirection: 'row',
        flexWrap: 'wrap',
        gap: 8,
    },
    optionButton: {
        flexDirection: 'row',
        alignItems: 'center',
        backgroundColor: '#334155',
        paddingHorizontal: 12,
        paddingVertical: 8,
        borderRadius: 8,
        borderWidth: 1,
        borderColor: 'transparent',
    },
    optionButtonActive: {
        borderColor: '#38bdf8',
        backgroundColor: 'rgba(56, 189, 248, 0.1)',
    },
    optionText: {
        color: '#94a3b8',
        fontSize: 14,
        marginRight: 4,
    },
    optionTextActive: {
        color: '#38bdf8',
        fontWeight: '600',
    },
    applyButton: {
        backgroundColor: '#0ea5e9',
        paddingVertical: 14,
        borderRadius: 12,
        alignItems: 'center',
        marginTop: 30,
    },
    applyButtonText: {
        color: 'white',
        fontSize: 16,
        fontWeight: 'bold',
    }
});

export default PlayerScreen;
