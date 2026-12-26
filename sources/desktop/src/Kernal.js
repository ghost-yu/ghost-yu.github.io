import React, { Component } from 'react';
import _ from 'lodash';
import { ThemeProvider } from 'styled-components';
import Helmet from 'react-helmet';
import {
  Window, WindowHeader, WindowContent,
} from 'react95';
import { HashRouter, Switch, Route } from 'react-router-dom';

import Util from './components/Util';

import { DesktopContextProvider } from './DesktopContext';

import PopupWindow from './components/PopupWindow';
import WindowHead from './components/WindowHead';
import { NotFoundBody } from './components/windows/NotFound';
import Copyright from './components/additional/Copyright';
import CRTSwitch from './components/additional/CRTSwitch';
import { MainWindowBody } from './components/MainWindow';
import WindowsList from './components/WindowsList';
import LoaderCursor from './components/additional/LoaderCursor';


import PippoTheme from './themes/PippoTheme';
import PippoDistracted from './themes/PippoDistracted';

import './Kernal.css';

const backgroundImages = require.context('./resources/images/backgrounds', true);

class Kernal extends Component {
  constructor(props) {
    super(props);

    this.scrollTopElement = React.createRef();

    this.loadingIconTimeout = undefined;

    this.state = {
      bgWallpapers: backgroundImages.keys(),
      bgIndex: Number(localStorage.getItem('diaryWallpaper') || 0) % backgroundImages.keys().length,
      showLoaderPointer: false,
      displayWindowBody: true,
      pageBodyRoutes: undefined,
      isBrokenScreen: false,
      crtEnabled: localStorage.getItem('crt') === null
        ? !window.matchMedia('(prefers-reduced-motion: reduce)').matches
        : localStorage.getItem('crt') === 'true',
      mainTheme: PippoTheme,
      mainUnfocusedTheme: PippoDistracted,
      windowsList: WindowsList(),
    };
  }

  componentDidMount() {
    const { windowsList } = this.state;

    window.addEventListener('popstate', this.changeTheme);
    document.addEventListener('keydown', this.closeTopWindow);
    const pageBodyRoutes = Object.keys(windowsList)
      .filter(window => _.get(windowsList, `${window}.hasFullScreen`))
      .map((window, index) => {
        const WindowBodyComponent = _.get(windowsList, `${window}.body`);

        return <Route
          exact
          key={ `${window}_${index}` }
          path={ `/${window}` }
          component={ () => <WindowBodyComponent
            windowsList={ windowsList }
            resetWindows={ this.resetWindows }
            openWindow={ this.openWindow }
            focusWindow={ this.focusWindow }
            closeWindow={ this.closeWindow }
            isWindowOpened={ this.isWindowOpened }
            isFullscreen={ true }
            poweroff={ this.poweroff }
            windowName={ window }
          /> }
        />;
      });

    this.changeTheme();

    this.setState({
      pageBodyRoutes,
    });
  }

  componentWillUnmount() {
    if (this.loadingIconTimeout) {
      clearTimeout(this.loadingIconTimeout);
    }

    document.removeEventListener('keydown', this.closeTopWindow);
    window.removeEventListener('popstate', this.changeTheme);
  }

  isInSpecialState = () => false;

  onLeftsideButton = () => {
    if (!this.isWindowOpened('credits')) {
      this.openWindow('credits');
    } else {
      this.focusWindow('credits');
    }
  }

  resetWindows = () => {
    this.setState({ windowsList: WindowsList() });
  }

  openWindow = (windowName, subWindow = false) => {
    const { windowsList } = this.state;

    const openWindowFunction = () => {
      _.set(windowsList, `${windowName}.opened`, true);
      this.focusWindow(windowName);
      this.setState({ windowsList });

      if (this.scrollTopElement.current !== null) {
        this.scrollTopElement.current.scrollIntoView({ behavior: 'smooth' });
      }
    };

    if (subWindow) {
      // this delay for the sub window is created to solve an annoying bug:
      // when open window is called to open a sub window the focus erroneously goes back
      // to the original window who called the sub window thus hiding the sub window.
      Util.delay(10).then(openWindowFunction);
    } else {
      this.loadingIconTimeout = setTimeout(() => {
        this.setState({ showLoaderPointer: false });
      }, 1200);

      openWindowFunction();

      this.setState({ showLoaderPointer: true });
    }
  }

  closeWindow = (windowName) => {
    const { windowsList } = this.state;
    _.set(windowsList, `${windowName}.opened`, false);

    const parent = document.getElementById('windows-list');
    const domElements = Array.prototype.slice.call(parent.childNodes).slice().reverse();
    const topWindowDiv = domElements.find(element => element.hasChildNodes()
      && element.id !== windowName);

    if (topWindowDiv !== undefined) {
      Util.delay(10).then(() => this.focusWindow(topWindowDiv.id));
    }

    this.setState({ windowsList });
  }

  closeAllWindows = () => {
    const { windowsList } = this.state;

    Object.keys(windowsList).forEach((window) => {
      this.closeWindow(window);
    });
  }

  isMainUnfocused = () => {
    const { windowsList, displayWindowBody } = this.state;

    const fullscreenWindow = _.last(window.location.href.split('/'));
    const windowsOpened = Object.keys(windowsList)
      .filter(windowName => this.isWindowOpened(windowName));

    return windowsOpened.length > 0
      && !(windowsOpened.length === 1 && _.first(windowsOpened) === fullscreenWindow)
      && displayWindowBody;
  }

  isWindowOpened = (windowName) => {
    const { windowsList } = this.state;
    return _.get(windowsList, `${windowName}.opened`)
      || _.last(window.location.href.split('/')) === windowName;
  }

  closeTopWindow = (event) => {
    if (event.keyCode === 27) { // pressed ESC key
      const parent = document.getElementById('windows-list');
      const domElements = Array.prototype.slice.call(parent.childNodes).slice().reverse();
      const topWindowDiv = domElements.find(element => element.hasChildNodes());

      if (topWindowDiv !== undefined) {
        this.closeWindow(topWindowDiv.id);
      }
    }
  }

  focusWindow = (chosenWindow) => {
    const chosenWindowDiv = document.getElementById(chosenWindow);
    const windowsContainer = document.getElementById('windows-list');
    const lastElement = windowsContainer.lastChild;

    const domElements = Array.prototype.slice.call(windowsContainer.childNodes).slice().reverse();
    const topWindowOpened = domElements.find(element => element.hasChildNodes());

    // make sure the window we chose is not already on top of the others
    if (chosenWindow !== lastElement.previousSibling.id || topWindowOpened === undefined) {
      if (windowsContainer.moveBefore) {
        windowsContainer.moveBefore(chosenWindowDiv, lastElement);
      } else {
        windowsContainer.insertBefore(chosenWindowDiv, lastElement);
      }

      const { windowsList } = this.state;
      _.set(windowsList, `${chosenWindowDiv.previousSibling.id}.focused`, false);
      _.set(windowsList, `${chosenWindowDiv.id}.focused`, true);
      this.setState({ windowsList });
    }
  }

  changeTheme = () => {
    const { windowsList } = this.state;

    const pageName = _.last(window.location.href.split('/'));
    const newTheme = _.get(windowsList, `${pageName}.windowTheme`, PippoTheme);
    const newUnfocusedTheme = _.get(windowsList, `${pageName}.unfocusedTheme`, PippoDistracted);

    this.setState({ mainTheme: newTheme, mainUnfocusedTheme: newUnfocusedTheme });
  }

  toggleCRT = () => {
    const { crtEnabled } = this.state;
    localStorage.setItem('crt', JSON.stringify(!crtEnabled));
    this.setState({ crtEnabled: !crtEnabled });
  }

  generateWallpaper = () => {
    const { bgIndex, bgWallpapers } = this.state;

    const nextImageIndex = (bgIndex + 2) % bgWallpapers.length;
    new Image().src = backgroundImages(bgWallpapers[nextImageIndex]);

    const nextIndex = (bgIndex + 1) % bgWallpapers.length;

    localStorage.setItem('diaryWallpaper', JSON.stringify(nextIndex));
    this.setState({ bgIndex: nextIndex });
  }

  toggleBody = () => {
    const { displayWindowBody } = this.state;

    this.setState({ displayWindowBody: !displayWindowBody });
  }

  poweroff = () => window.location.assign('/');

  renderMainWindow = () => {
    const { windowsList } = this.state;

    return (<MainWindowBody
      windowsList={ windowsList }
      resetWindows={ this.resetWindows }
      openWindow={ this.openWindow }
      focusWindow={ this.focusWindow }
      closeWindow={ this.closeWindow }
      isWindowOpened={ this.isWindowOpened }
    />);
  }

  renderPopupWindows = () => {
    const { windowsList } = this.state;

    return Object.keys(windowsList).map((window, index) => {
      const windowOpened = _.get(windowsList, `${window}.opened`);
      const windowFocused = _.get(windowsList, `${window}.focused`);
      const windowHeader = _.get(windowsList, `${window}.header`);
      const hasFullScreen = _.get(windowsList, `${window}.hasFullScreen`);
      const hasCustomBody = _.get(windowsList, `${window}.hasCustomBody`);
      const tiltAnimation = _.get(windowsList, `${window}.tiltAnimation`);
      const canCloseWindow = _.get(windowsList, `${window}.canCloseWindow`);
      const windowBody = _.get(windowsList, `${window}.body`);
      const windowTheme = _.get(windowsList, `${window}.windowTheme`);
      const unfocusedTheme = _.get(windowsList, `${window}.unfocusedTheme`);

      return <div
        key={ `${window}_${index}` }
        id={ window }
        style={ { position: 'relative' } }
        onClick={ () => this.focusWindow(window) }
      >{
          windowOpened
            && <PopupWindow
              closeWindow={ this.closeWindow }
              openWindow={ this.openWindow }
              isWindowOpened={ this.isWindowOpened }
              poweroff={ this.poweroff }
              focused={ windowFocused }
              header={ windowHeader }
              body={ windowBody }
              windowName={ window }
              hasCustomBody={ hasCustomBody }
              displayExtraActions={ hasFullScreen }
              tiltAnimation={ tiltAnimation }
              displayCloseButton={ canCloseWindow }
              windowTheme={ windowTheme }
              unfocusedTheme={ unfocusedTheme }
            />
        }
      </div>;
    });
  }

  render() {
    const {
      bgWallpapers, bgIndex, displayWindowBody, pageBodyRoutes, showLoaderPointer, crtEnabled,
      isBrokenScreen, mainTheme, mainUnfocusedTheme,
    } = this.state;

    const eggTriggered = false;
    const hackedBackground = backgroundImages(bgWallpapers[bgIndex]);

    return (
      <HashRouter>
        <div ref={ this.scrollTopElement } />
        <div className='window-centered' style={ { display: isBrokenScreen ? 'none' : 'block' } }>
          <div style={ { display: this.isInSpecialState() ? 'none' : 'block' } }>
            <Helmet>
              <style>
                {
                  `body {
                    background: url(${eggTriggered ? hackedBackground : backgroundImages(bgWallpapers[bgIndex])});
                    background-color : #000000;
                  }`
                }
              </style>
            </Helmet>
            <ThemeProvider theme={ this.isMainUnfocused() ? mainUnfocusedTheme : mainTheme }>
              <DesktopContextProvider>
                <Window shadow={ true } style={ { width: '100%' } }>
                  <WindowHeader>
                    <WindowHead
                      onLeftsideButton={ this.onLeftsideButton }
                      isLeftsideButtonActive={ this.isWindowOpened('credits') }
                      onClickLeft={ this.toggleBody }
                      onClickMiddle={ this.generateWallpaper }
                      onRightClick={ this.poweroff }
                    />
                  </WindowHeader>
                  <WindowContent style={ { display: displayWindowBody ? 'block' : 'none' } }>
                    <div id='windows-list'>{this.renderPopupWindows()}</div>
                    <Switch>
                      <Route exact path='/' component={ this.renderMainWindow }/>
                      {pageBodyRoutes}
                      <Route component={ NotFoundBody }/>
                    </Switch>
                    <Copyright onClickWatermark={ this.onLeftsideButton } />
                    <CRTSwitch toggle={ this.toggleCRT } crtEnabled={ crtEnabled } />
                  </WindowContent>
                </Window>
              </DesktopContextProvider>
            </ThemeProvider>
          </div>
        </div>
        { showLoaderPointer && <LoaderCursor /> }
        { crtEnabled && <div className='scan-lines'></div> }
      </HashRouter>
    );
  }
}

export default Kernal;
