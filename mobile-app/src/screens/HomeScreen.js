import React, { useState } from 'react';
import { View, Text, TouchableOpacity, StyleSheet, ActivityIndicator, Alert, Dimensions, StatusBar, Image } from 'react-native';
import DocumentPicker from 'react-native-document-picker';
import { uploadVideo } from '../services/api';

const { width } = Dimensions.get('window');

const HomeScreen = ({ navigation }) => {
    const [loading, setLoading] = useState(false);
    const [uploadProgress, setUploadProgress] = useState(0);

    const pickVideo = async () => {
        try {
            const res = await DocumentPicker.pick({
                type: [DocumentPicker.types.video],
            });

            const video = res[0];
            console.log('>>> Video picked:', video);

            // Basic validation
            if (video.size > 500 * 1024 * 1024) { // 500MB limit check hint
                Alert.alert('Warning', 'File is large. Upload might take a while.');
            }

            setLoading(true);
            setUploadProgress(0);

            // Upload with progress
            console.log('>>> Triggering uploadVideo API call...');
            const uploadResult = await uploadVideo(
                video.uri,
                video.name,
                video.type,
                (percent) => setUploadProgress(percent)
            );
            console.log('>>> uploadVideo result in UI:', uploadResult);

            setLoading(false);
            setUploadProgress(100);

            // Small delay to show 100%
            setTimeout(() => {
                navigation.navigate('Player', { taskId: uploadResult.task_id, originalVideo: video.uri });
            }, 500);

        } catch (err) {
            setLoading(false);
            if (DocumentPicker.isCancel(err)) {
                console.log('>>> User cancelled video picking');
            } else {
                console.error('>>> HomeScreen pickVideo error:', err);
                if (err.code === 'ECONNABORTED') {
                    Alert.alert('Timeout', 'Upload took too long. Please check your connection or try a smaller file.');
                } else if (err.message && err.message.includes('timeout')) {
                    Alert.alert('Timeout', 'The request timed out. The server might be busy or the file is too large.');
                } else {
                    Alert.alert('Error', `Failed to upload video: ${err.message || 'Ensure the backend is running.'}`);
                }
            }
        }
    };

    return (
        <View style={styles.container}>
            <StatusBar barStyle="light-content" backgroundColor="#0f172a" />

            <View style={styles.header}>
                <Text style={styles.title}>AI Video Player</Text>
                <Text style={styles.subtitle}>Enhance. Translate. Dub.</Text>
            </View>

            <View style={styles.content}>
                {loading ? (
                    <View style={styles.progressContainer}>
                        <ActivityIndicator size="large" color="#38bdf8" style={{ marginBottom: 20 }} />
                        <Text style={styles.progressText}>Uploading Video...</Text>
                        <Text style={styles.percentText}>{uploadProgress}%</Text>

                        <View style={styles.progressBarBg}>
                            <View style={[styles.progressBarFill, { width: `${uploadProgress}%` }]} />
                        </View>
                        <Text style={styles.hintText}>Please do not close the app</Text>
                    </View>
                ) : (
                    <TouchableOpacity style={styles.uploadCard} onPress={pickVideo} activeOpacity={0.8}>
                        <View style={styles.iconCircle}>
                            <View style={styles.plusIconHorizontal} />
                            <View style={styles.plusIconVertical} />
                        </View>
                        <Text style={styles.cardTitle}>Upload Video</Text>
                        <Text style={styles.cardSubtitle}>Tap to select from storage</Text>
                    </TouchableOpacity>
                )}
            </View>

            <View style={styles.footer}>
                <Text style={styles.footerText}>Powered by Advanced AI</Text>
            </View>
        </View>
    );
};

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#0f172a', // Deep elegant blue
        padding: 20,
    },
    header: {
        marginTop: 100,
        alignItems: 'center',
    },
    title: {
        fontSize: 28,
        fontWeight: 'bold',
        color: '#f8fafc',
        letterSpacing: 1,
    },
    subtitle: {
        fontSize: 16,
        color: '#94a3b8',
        marginTop: 5,
        letterSpacing: 0.5,
    },
    content: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
    },
    uploadCard: {
        width: width * 0.8,
        height: width * 0.8, // Square-ish
        backgroundColor: '#1e293b',
        borderRadius: 30,
        justifyContent: 'center',
        alignItems: 'center',
        elevation: 10, // Android shadow
        shadowColor: '#38bdf8', // iOS shadow
        shadowOffset: { width: 0, height: 10 },
        shadowOpacity: 0.3,
        shadowRadius: 20,
        borderWidth: 1,
        borderColor: 'rgba(56, 189, 248, 0.2)',
    },
    iconCircle: {
        width: 80,
        height: 80,
        borderRadius: 40,
        backgroundColor: 'rgba(56, 189, 248, 0.1)',
        justifyContent: 'center',
        alignItems: 'center',
        marginBottom: 20,
    },
    plusIconHorizontal: {
        position: 'absolute',
        width: 30,
        height: 4,
        backgroundColor: '#38bdf8',
        borderRadius: 2,
    },
    plusIconVertical: {
        position: 'absolute',
        width: 4,
        height: 30,
        backgroundColor: '#38bdf8',
        borderRadius: 2,
    },
    cardTitle: {
        fontSize: 22,
        fontWeight: 'bold',
        color: '#e2e8f0',
        marginBottom: 8,
    },
    cardSubtitle: {
        fontSize: 14,
        color: '#64748b',
    },
    progressContainer: {
        width: '100%',
        alignItems: 'center',
        padding: 20,
    },
    progressText: {
        fontSize: 18,
        color: '#e2e8f0',
        marginBottom: 10,
        fontWeight: '600',
    },
    percentText: {
        fontSize: 32,
        fontWeight: 'bold',
        color: '#38bdf8',
        marginBottom: 20,
    },
    progressBarBg: {
        width: '100%',
        height: 10,
        backgroundColor: '#334155',
        borderRadius: 5,
        overflow: 'hidden',
    },
    progressBarFill: {
        height: '100%',
        backgroundColor: '#38bdf8',
        borderRadius: 5,
    },
    hintText: {
        marginTop: 20,
        color: '#64748b',
        fontSize: 14,
    },
    footer: {
        paddingBottom: 20,
        alignItems: 'center',
    },
    footerText: {
        color: '#475569',
        fontSize: 12,
        fontWeight: 'bold',
        textTransform: 'uppercase',
        letterSpacing: 2,
    }
});

export default HomeScreen;
