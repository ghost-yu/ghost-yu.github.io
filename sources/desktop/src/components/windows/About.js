import React, { Component } from 'react';
import profile from '../../resources/profile';
import aboutIcon from '../../resources/icons/guestbook.png';

import './About.css';

const { notes } = profile;

class AboutHeader extends Component {
  render = () => (
    <React.Fragment>
      <img src={ aboutIcon } alt='' style={ { height: '15px' } }/> 散步日记 · {notes[this.props.windowName].short}
    </React.Fragment>
  )
}

class AboutBody extends Component {
  state = {
    myAvatarImgLoaded: false,
  };

  render = () => {
    const { myAvatarImgLoaded } = this.state;
    const entry = notes[this.props.windowName];

    return (
      <div className='text-container'>
        <img
          src={ aboutIcon }
          alt={ entry.alt }
          className='avatar-picture'
          style={ { display: myAvatarImgLoaded ? 'none' : 'block' } }
        />
        <img
          src={ entry.photo }
          alt={ entry.alt }
          className='avatar-picture'
          style={ { display: myAvatarImgLoaded ? 'block' : 'none' } }
          onLoad={ () => { this.setState({ myAvatarImgLoaded: true }); } }
        />
        <span style={ { fontWeight: 'bold', fontSize: '1.5em' } }>{entry.title}</span>
        {entry.paragraphs.map((line, i) => <p key={ i }>{line}</p>)}
        <p>
          {entry.date} · <a href={ entry.link }>图文版</a> · <a href='/life/journal/'>全部日记</a>
        </p>
      </div>
    );
  }
}

export { AboutHeader, AboutBody };
