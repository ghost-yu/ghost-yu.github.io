import React, { Component } from 'react';
import {
  Button, Anchor, Cutout,
} from 'react95';

import Util from '../Util';

import './Footer.css';

import profile from '../../resources/profile';
import clockIcon from '../../resources/icons/clock.png';
import codeIconLight from '../../resources/icons/code_light.gif';
import codeIconDark from '../../resources/icons/code_dark.gif';

class Footer extends Component {
  state = {
    lastUpdated: profile.latest,
    codeIcon: codeIconLight,
  }

  componentDidMount() {
    if (Util.isDarkModeEnabled()) {
      this.setState({ codeIcon: codeIconDark });
    }
  }

  renderLastCommitButton() {
    const { lastUpdated } = this.state;
    const { disabled } = this.props;

    const displayDate = lastUpdated.date.slice(0, 10).replace(/-/g, '.');

    const buttonContent = (
      <React.Fragment>
        <img src={ clockIcon } className="small-icon" alt="clock"/>
        <figcaption>最近一篇 {displayDate}</figcaption>
      </React.Fragment>
    );

    return disabled ? (
      <Button fullWidth disabled={ disabled }>
        {buttonContent}
      </Button>
    ) : (
      <Anchor
        href={ lastUpdated.link }
        style={ { color: '#000000', textDecoration: 'none' } }
      >
        <Button fullWidth>
          {buttonContent}
        </Button>
      </Anchor>
    );
  }

  render() {
    const { codeIcon } = this.state;
    const { active, onClick, disabled } = this.props;

    return (
      <Cutout className='footer-cut-out'>
        <div className='footer-buttons' style={ { float: 'left' } }>
          <Button fullWidth active={ active } disabled={ disabled } onClick={ onClick }>
            <img src={ codeIcon } className='small-icon' alt="code"/>
            <figcaption>关于这台电脑</figcaption>
          </Button>
        </div>
        <div className='footer-buttons' style={ { float: 'right' } }>
          {this.renderLastCommitButton()}
        </div>
      </Cutout>
    );
  }
}

export default Footer;
