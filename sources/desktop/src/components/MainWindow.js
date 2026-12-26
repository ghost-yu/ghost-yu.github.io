import React, { Component } from 'react';
import {
  Cutout, Button, Anchor,
} from 'react95';

import profile from '../resources/profile';
import MainWindowFooter from './additional/Footer';

import './MainWindow.css';

import laptopIcon from '../resources/icons/laptop.gif';
import contactIcon from '../resources/icons/contact.gif';
import blogIcon from '../resources/icons/blog.gif';
import projectsIcon from '../resources/icons/development.gif';
import trashIcon from '../resources/icons/trash.gif';
import linksIcon from '../resources/icons/links.gif';
import musicIcon from '../resources/icons/music.gif';
import guestbookIcon from '../resources/icons/guestbook.png';
import loopTVIcon from '../resources/icons/loopTV.gif';
import pizzaIcon from '../resources/icons/pizza.gif';
import lightbulbIcon from '../resources/icons/lightbulb.gif';



class MainWindowHeader extends Component {
  render = () => {

    return (
      <span>
        {profile.name}的电脑
      </span>
    );
  }
}

class MainWindowBody extends Component {
  componentWillUnmount() {
    this.props.resetWindows();
  }

  openWindowIfNotOpened = (windowName) => {
    const { openWindow, isWindowOpened } = this.props;

    if (!isWindowOpened(windowName)) {
      openWindow(windowName);
    } else {
      this.props.focusWindow(windowName);
    }
  }

  render() {
    const { isWindowOpened } = this.props;
    const eggTriggered = false;

    return (
      <React.Fragment>
        <Cutout className='cut-out'>
          <div className='last-row-icons'>
            <Button id='cestino_icon' size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: localStorage.getItem('fixed') ? 'none' : 'inline-block' } }
              onClick={ () => this.openWindowIfNotOpened('cestino') }
              disabled={ eggTriggered }
              active={ isWindowOpened('cestino') }
            >
              <img src={ trashIcon } className='icon' alt="trash"/>
              { !eggTriggered && <figcaption className='icon-caption'>废纸篓</figcaption> }
            </Button>
          </div>
          <div className='first-row-icons'>
            <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              onClick={ () => this.openWindowIfNotOpened('platform') }
              active={ isWindowOpened('platform') }
            >
              <img src={ contactIcon } className='icon' alt=""/>
              <figcaption className='icon-caption'>{profile.notes.platform.short}</figcaption>
            </Button>
            <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              onClick={ () => this.openWindowIfNotOpened('window') }
              active={ isWindowOpened('window') }
            >
              <img src={ lightbulbIcon } className='icon' alt=""/>
              <figcaption className='icon-caption'>{profile.notes.window.short}</figcaption>
            </Button>
            <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              onClick={ () => this.openWindowIfNotOpened('lanterns') }
              active={ isWindowOpened('lanterns') }
            >
              <img src={ pizzaIcon } className='icon' alt=""/>
              <figcaption className='icon-caption'>{profile.notes.lanterns.short}</figcaption>
            </Button>
            <Anchor
              href='/'
              style={ { color: '#000000', textDecoration: 'none' } }
              aria-label="回主页"
            >
              <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              >
                <img src={ linksIcon } className='icon' alt=""/>
                <figcaption className='icon-caption'>回主页</figcaption>
              </Button>
            </Anchor>
            <Anchor
              href='/academic/'
              style={ { color: '#000000', textDecoration: 'none' } }
              aria-label="学术简历"
            >
              <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              >
                <img src={ musicIcon } className='icon' alt=""/>
                <figcaption className='icon-caption'>学术简历</figcaption>
              </Button>
            </Anchor>
            <Anchor
              href='/life/journal/'
              style={ { color: '#000000', textDecoration: 'none' } }
              aria-label="日记本"
            >
              <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              >
                <img src={ guestbookIcon } className='icon' alt=""/>
                <figcaption className='icon-caption'>日记本</figcaption>
              </Button>
            </Anchor>
            <Anchor
              href='/work/'
              style={ { color: '#000000', textDecoration: 'none' } }
              aria-label="工作"
            >
              <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              >
                <img src={ laptopIcon } className='icon' alt=""/>
                <figcaption className='icon-caption'>工作</figcaption>
              </Button>
            </Anchor>
            <Anchor
              href='/share/'
              style={ { color: '#000000', textDecoration: 'none' } }
              aria-label="分享"
            >
              <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              >
                <img src={ loopTVIcon } className='icon' alt=""/>
                <figcaption className='icon-caption'>分享</figcaption>
              </Button>
            </Anchor>
            <Anchor
              href='/share/night-route/'
              style={ { color: '#000000', textDecoration: 'none' } }
              aria-label="末班车"
            >
              <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              >
                <img src={ blogIcon } className='icon' alt=""/>
                <figcaption className='icon-caption'>末班车</figcaption>
              </Button>
            </Anchor>
            <Anchor
              href='/work/projects/night-bus/'
              style={ { color: '#000000', textDecoration: 'none' } }
              aria-label="声音地图"
            >
              <Button size='lg' square className='button-item' style={ { width: '85px', height: '85px', display: 'inline-block' } }
              >
                <img src={ projectsIcon } className='icon' alt=""/>
                <figcaption className='icon-caption'>声音地图</figcaption>
              </Button>
            </Anchor>
          </div>
        </Cutout>
        <MainWindowFooter
          onClick={ () => this.openWindowIfNotOpened('credits') }
          disabled={ eggTriggered }
          active={ isWindowOpened('credits') }
        />
      </React.Fragment>
    );
  }
}

export { MainWindowHeader, MainWindowBody };
