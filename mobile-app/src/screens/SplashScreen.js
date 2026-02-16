import React, { useEffect, useRef } from 'react';
import { View, StyleSheet, Animated, Image, Dimensions, Easing } from 'react-native';

const { width, height } = Dimensions.get('window');

const Ripple = ({ delay }) => {
    const scale = useRef(new Animated.Value(0)).current;
    const opacity = useRef(new Animated.Value(1)).current;

    useEffect(() => {
        const loop = Animated.loop(
            Animated.parallel([
                Animated.timing(scale, {
                    toValue: 4,
                    duration: 3000,
                    delay: delay,
                    easing: Easing.out(Easing.ease),
                    useNativeDriver: true,
                }),
                Animated.timing(opacity, {
                    toValue: 0,
                    duration: 3000,
                    delay: delay,
                    easing: Easing.out(Easing.ease),
                    useNativeDriver: true,
                }),
            ])
        );
        loop.start();
    }, [scale, opacity, delay]);

    return (
        <Animated.View
            style={[
                styles.ripple,
                {
                    transform: [{ scale }],
                    opacity,
                },
            ]}
        />
    );
};

const SplashScreen = ({ navigation }) => {
    // Logo Animation
    const fadeAnim = useRef(new Animated.Value(0)).current;
    const scaleAnim = useRef(new Animated.Value(0.5)).current;
    const translateY = useRef(new Animated.Value(50)).current;

    useEffect(() => {
        // Logo Entrance
        Animated.parallel([
            Animated.timing(fadeAnim, {
                toValue: 1,
                duration: 1000,
                useNativeDriver: true,
            }),
            Animated.spring(scaleAnim, {
                toValue: 1,
                friction: 6,
                tension: 40,
                useNativeDriver: true,
            }),
            Animated.timing(translateY, {
                toValue: 0,
                duration: 1000,
                easing: Easing.out(Easing.cubic),
                useNativeDriver: true,
            })
        ]).start();

        // Navigate to Home screen after 3.5 seconds
        const timer = setTimeout(() => {
            // Use replace to prevent going back to Splash
            // We can add a custom transition in the Navigator config, but here we can't easily control it without access to App.js or NavigationContainer.
            // However, a smooth exit animation here can mimic it.

            // Exit Animation (Expanding into screen)
            Animated.parallel([
                Animated.timing(scaleAnim, {
                    toValue: 20, // Expand significantly to cover screen
                    duration: 500,
                    useNativeDriver: true,
                }),
                Animated.timing(fadeAnim, {
                    toValue: 0,
                    duration: 400,
                    useNativeDriver: true,
                })
            ]).start(() => {
                navigation.replace('Home');
            });

        }, 3500);

        return () => clearTimeout(timer);
    }, [fadeAnim, scaleAnim, navigation]);

    return (
        <View style={styles.container}>
            {/* Water Ripples */}
            <View style={styles.rippleContainer}>
                <Ripple delay={0} />
                <Ripple delay={1000} />
                <Ripple delay={2000} />
            </View>

            {/* Logo */}
            <Animated.View
                style={[
                    styles.logoContainer,
                    {
                        opacity: fadeAnim,
                        transform: [
                            { scale: scaleAnim },
                            { translateY: translateY }
                        ],
                    },
                ]}
            >
                <Image
                    source={require('../../logo.png')}
                    style={styles.logo}
                    resizeMode="contain"
                />
            </Animated.View>
        </View>
    );
};

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#0f172a', // Deep elegant blue/slate
        justifyContent: 'center',
        alignItems: 'center',
        overflow: 'hidden',
    },
    rippleContainer: {
        ...StyleSheet.absoluteFillObject,
        justifyContent: 'center',
        alignItems: 'center',
    },
    ripple: {
        position: 'absolute',
        width: 150,
        height: 150,
        borderRadius: 75,
        backgroundColor: 'rgba(56, 189, 248, 0.3)', // Cyan-ish ripple
    },
    logoContainer: {
        width: 180,
        height: 180,
        justifyContent: 'center',
        alignItems: 'center',
        // Add a backdrop for the logo to pop
        backgroundColor: 'rgba(255,255,255,0.1)',
        borderRadius: 40,
        padding: 20,
    },
    logo: {
        width: '100%',
        height: '100%',
    },
});

export default SplashScreen;
