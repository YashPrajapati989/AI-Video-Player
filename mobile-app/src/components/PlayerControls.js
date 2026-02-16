import React, { useState } from 'react';
import { View, Text, TouchableOpacity, StyleSheet, Dimensions, Platform } from 'react-native';
import Slider from '@react-native-community/slider';
import {
    Play, Pause, RotateCcw, RotateCw, Volume2, VolumeX,
    Settings, Maximize, Languages, Monitor, ChevronLeft, ChevronRight, Download
} from 'lucide-react-native';

const { width } = Dimensions.get('window');

const PlayerControls = ({
    playing,
    onPlayPause,
    currentTime,
    duration,
    onSeek,
    onSkipBack,
    onSkipForward,
    onToggleMute,
    isMuted,
    onOpenSettings,
    onToggleRotation,
    currentResolution,
    currentLanguage,
    showControls,
    onDownload,
    isProcessed
}) => {
    const [isDragging, setIsDragging] = useState(false);
    const [dragValue, setDragValue] = useState(0);

    const formatTime = (seconds) => {
        const min = Math.floor(seconds / 60);
        const sec = Math.floor(seconds % 60);
        return `${min}:${sec < 10 ? '0' : ''}${sec}`;
    };

    // if (!showControls) return null; // Removed to prevent unmounting

    return (
        <View style={styles.overlay}>
            {/* Top Controls */}
            <View style={styles.topControls}>
                {isProcessed && (
                    <TouchableOpacity onPress={onDownload} style={styles.iconButton}>
                        <Download color="white" size={24} />
                    </TouchableOpacity>
                )}
                <TouchableOpacity onPress={onOpenSettings} style={styles.iconButton}>
                    <Settings color="white" size={24} />
                </TouchableOpacity>
            </View>

            {/* Bottom Controls */}
            <View style={styles.bottomControls}>
                {/* Seek Bar and Time */}
                <View style={styles.progressContainer}>
                    <Text style={styles.timeText}>{formatTime(isDragging ? dragValue : currentTime)}</Text>
                    <Slider
                        style={styles.slider}
                        minimumValue={0}
                        maximumValue={duration || 1}
                        value={isDragging ? dragValue : currentTime}
                        onSlidingStart={() => {
                            setIsDragging(true);
                        }}
                        onValueChange={(val) => {
                            setDragValue(val);
                        }}
                        onSlidingComplete={(val) => {
                            setIsDragging(false);
                            onSeek(val);
                        }}
                        minimumTrackTintColor="#FF0000"
                        maximumTrackTintColor="rgba(255, 255, 255, 0.4)"
                        thumbTintColor="#FF0000"
                        thumbImage={undefined} // Ensures default thumb is used or we can use a custom one
                    />
                    <Text style={styles.timeText}>{formatTime(duration)}</Text>
                </View>

                {/* Action Buttons Row */}
                <View style={styles.controlsRow}>
                    <View style={styles.leftGroup}>
                        <TouchableOpacity onPress={onToggleMute} style={styles.iconButton}>
                            {isMuted ? <VolumeX color="white" size={24} /> : <Volume2 color="white" size={24} />}
                        </TouchableOpacity>
                    </View>

                    <View style={styles.centerGroup}>
                        <TouchableOpacity onPress={onSkipBack} style={styles.skipButtonContainer}>
                            <RotateCcw color="white" size={24} />
                            <Text style={styles.skipText}>10</Text>
                        </TouchableOpacity>

                        <TouchableOpacity onPress={onPlayPause} style={styles.playButton}>
                            {playing ? <Pause color="white" size={32} fill="white" /> : <Play color="white" size={32} fill="white" />}
                        </TouchableOpacity>

                        <TouchableOpacity onPress={onSkipForward} style={styles.skipButtonContainer}>
                            <RotateCw color="white" size={24} />
                            <Text style={styles.skipText}>10</Text>
                        </TouchableOpacity>
                    </View>

                    <View style={styles.rightGroup}>
                        <TouchableOpacity onPress={onToggleRotation} style={styles.rotateButton}>
                            <RotateCw color="white" size={24} />
                        </TouchableOpacity>
                    </View>
                </View>
            </View>
        </View>
    );
};

const styles = StyleSheet.create({
    overlay: {
        ...StyleSheet.absoluteFillObject,
        backgroundColor: 'rgba(0, 0, 0, 0.4)',
        justifyContent: 'space-between',
    },
    topControls: {
        flexDirection: 'row',
        justifyContent: 'flex-end',
        paddingTop: Platform.OS === 'ios' ? 60 : 40,
        paddingHorizontal: 20,
    },
    bottomControls: {
        paddingBottom: Platform.OS === 'ios' ? 40 : 20,
        paddingHorizontal: 20,
    },
    progressContainer: {
        flexDirection: 'row',
        alignItems: 'center',
        marginBottom: 20, // Increased margin
        zIndex: 200,      // Higher zIndex
    },
    slider: {
        flex: 1,
        height: 60,       // Increased height for easier touch
        marginHorizontal: 10,
        zIndex: 200,
    },
    timeText: {
        color: 'white',
        fontSize: 12,
        fontWeight: '600',
        fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace',
    },
    controlsRow: {
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-between',
    },
    leftGroup: {
        flexDirection: 'row',
        alignItems: 'center',
        width: 60,
    },
    centerGroup: {
        flexDirection: 'row',
        alignItems: 'center',
    },
    rightGroup: {
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'flex-end',
        width: 80,
    },
    iconButton: {
        padding: 8,
    },
    skipButtonContainer: {
        alignItems: 'center',
        justifyContent: 'center',
        padding: 8,
    },
    skipText: {
        color: 'white',
        fontSize: 10,
        fontWeight: 'bold',
        position: 'absolute',
        top: 14,
    },
    playButton: {
        width: 60,
        height: 60,
        borderRadius: 30,
        backgroundColor: 'rgba(255, 255, 255, 0.1)',
        justifyContent: 'center',
        alignItems: 'center',
        marginHorizontal: 10,
        borderWidth: 1,
        borderColor: 'rgba(255, 255, 255, 0.2)',
    },
    rotateButton: {
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: 'rgba(255, 255, 255, 0.15)',
        padding: 8,
        borderRadius: 8,
        borderWidth: 1,
        borderColor: 'rgba(255, 255, 255, 0.3)',
    },
});

export default PlayerControls;
