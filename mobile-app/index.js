/**
 * @format
 */

import { AppRegistry, LogBox } from 'react-native';
import {
    ColorPropType,
    EdgeInsetsPropType,
    PointPropType,
    ViewPropTypes,
} from 'deprecated-react-native-prop-types';

// Polyfill for deprecated PropTypes
const View = require('react-native/Libraries/Components/View/View');
const Text = require('react-native/Libraries/Text/Text');

View.propTypes = { style: ViewPropTypes };
Text.propTypes = { style: ViewPropTypes };

// Polyfill Top-level exports if needed by some older libs
if (!global.ColorPropType) global.ColorPropType = ColorPropType;
if (!global.EdgeInsetsPropType) global.EdgeInsetsPropType = EdgeInsetsPropType;
if (!global.PointPropType) global.PointPropType = PointPropType;
if (!global.ViewPropTypes) global.ViewPropTypes = ViewPropTypes;


import App from './App';
import { name as appName } from './package.json';

AppRegistry.registerComponent(appName, () => App);
