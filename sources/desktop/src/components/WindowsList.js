import { AboutHeader, AboutBody } from './windows/About';
import { CestinoHeader, CestinoBody } from './windows/Cestino';
import { CreditsHeader, CreditsBody } from './windows/Credits';

import PippoTheme from '../themes/PippoTheme';
import PippoDistracted from '../themes/PippoDistracted';
import PippoBleeding from '../themes/PippoBleeding';

export default function WindowsList() {
  const windowsList = {
    platform: {
      hasFullScreen: true,
      hasCustomBody: false,
      tiltAnimation: false,
      canCloseWindow: true,
      hasScreensaver: true,
      opened: false,
      focused: false,
      header: AboutHeader,
      body: AboutBody,
      windowTheme: PippoTheme,
      unfocusedTheme: PippoDistracted,
    },
    window: {
      hasFullScreen: true,
      hasCustomBody: false,
      tiltAnimation: false,
      canCloseWindow: true,
      hasScreensaver: true,
      opened: false,
      focused: false,
      header: AboutHeader,
      body: AboutBody,
      windowTheme: PippoTheme,
      unfocusedTheme: PippoDistracted,
    },
    lanterns: {
      hasFullScreen: true,
      hasCustomBody: false,
      tiltAnimation: false,
      canCloseWindow: true,
      hasScreensaver: true,
      opened: false,
      focused: false,
      header: AboutHeader,
      body: AboutBody,
      windowTheme: PippoTheme,
      unfocusedTheme: PippoDistracted,
    },
    credits: {
      hasFullScreen: true,
      hasCustomBody: false,
      tiltAnimation: false,
      canCloseWindow: true,
      hasScreensaver: true,
      opened: false,
      focused: false,
      header: CreditsHeader,
      body: CreditsBody,
      windowTheme: PippoTheme,
      unfocusedTheme: PippoDistracted,
    },
    cestino: {
      hasFullScreen: false,
      hasCustomBody: false,
      tiltAnimation: true,
      canCloseWindow: true,
      hasScreensaver: true,
      opened: false,
      focused: false,
      header: CestinoHeader,
      body: CestinoBody,
      windowTheme: PippoBleeding,
      unfocusedTheme: PippoDistracted,
    },
    // keep this entry last: focusWindow uses the last DOM node as a fixed marker
    marker: { opened: false, hasFullScreen: false },
  };

  return windowsList;
}
