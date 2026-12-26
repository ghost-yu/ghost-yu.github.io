import React, { Component } from 'react';
import {
  TabBody, Tab, Tabs, Cutout, Tooltip,
} from 'react95';

import profile from '../../resources/profile';
import configUrls from '../../resources/config-urls.json';

import licenseText from '../../resources/misc/LICENSE.txt';
import laptop from '../../resources/icons/laptop.gif';
import pizzaSlice from '../../resources/icons/slice.gif';
import blackCursor from '../../resources/icons/pointers/cursor.gif';

import './Credits.css';

class CreditsHeader extends Component {
  render = () => (
    <React.Fragment>
      关于这台电脑
    </React.Fragment>
  )
}

class CreditsBody extends Component {
  state = {
    activeTab: 0,
  }

  handleChangeTab = value => this.setState({ activeTab: value });

  render = () => {
    const { activeTab } = this.state;
    const tooltipMessage = '再来一片？';
    return (<div className='credits-window'>
      <div>
        <img src={ laptop } alt='电脑' className='mascot-picture' />
        这是{profile.name}的散步日记。
        <p>
          打开「{profile.notes.platform.short}」「{profile.notes.window.short}」或「{profile.notes.lanterns.short}」看便笺。点标题栏上的 ▦ 可以换桌布，右下角的 LCD 可以关掉扫描线。
        </p>
      </div>
      <Tabs value={ activeTab } onChange={ this.handleChangeTab } style={ { paddingTop: '10px' } }>
        <Tab style={ { cursor: `url(${blackCursor}), auto` } } value={ 0 }>出处</Tab>
        <Tab style={ { cursor: `url(${blackCursor}), auto` } } value={ 1 }>影像</Tab>
      </Tabs>
      <TabBody>
        <div style={ { marginTop: '-5px' } }>
          <Cutout style={ { backgroundColor: '#e9e8ff' } } shadow={ false }>
            <ul style={ { display: activeTab === 0 ? 'block' : 'none' } }>
              <li className='list-content'>桌面来自 <a href='https://simone.computer/' target='_blank' rel='noopener noreferrer'>Simone’s Computer</a>，© 2026 Simone Marzulli。</li>
              <li className='list-content'>沿用 <a href={ configUrls.repositoryUrl } target='_blank' rel='noopener noreferrer'>原版窗口与主题</a>，替换了内容、壁纸与链接，移除了联网应用。代码使用 <a href={ licenseText } target='_blank' rel='noopener noreferrer'>MIT 许可</a>。</li>
              <li className='list-content'>原作者的图标与动态图标原样使用，遵循 <a rel='license' href='https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans'>CC BY-NC-SA 4.0</a>。本站仅供非商业使用。</li>
              <li className='list-content'><a href='/life/licenses/credits.txt'>完整署名与许可</a></li>
            </ul>
            <ul style={ { display: activeTab === 1 ? 'block' : 'none' } }>
              <li className='list-content'><a href='https://unsplash.com/photos/8_9Rix4OvrM'>站台</a> · Tom Grünbauer</li>
              <li className='list-content'><a href='https://unsplash.com/photos/wbqGYlFqZvo'>夜窗</a> · Pedro Forester Da Silva</li>
              <li className='list-content'><a href='https://unsplash.com/photos/LrCfWqUssYU'>灯笼</a> · MChe Lee</li>
              <li className='list-content'><a href='https://unsplash.com/license'>Unsplash 许可</a></li>
              <li className='list-content'>桌布来自 <a href='/life/licenses/credits.txt'>Subtle Patterns</a>，由 Caveman、Matteo Di Capua 和 Atle Mo 制作。原样使用，遵循 <a href='https://creativecommons.org/licenses/by-sa/3.0/'>CC BY-SA 3.0</a>。</li>
            </ul>
          </Cutout>
        </div>
      </TabBody>
      <div style={ { paddingTop: '15px', textAlign: 'center' } }>
        <Tooltip text={ tooltipMessage } delay={ 100 }>
          <img src={ pizzaSlice } alt='pizza slice' />
        </Tooltip>
      </div>
    </div>);
  }
}

export { CreditsHeader, CreditsBody };
