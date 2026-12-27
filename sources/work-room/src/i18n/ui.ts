import type { Localized } from '../content/schema';

const same = (s: string): Localized => ({ tr: s, en: s });

export const ui = {
  insertCassette: same('请放入磁带_'),
  pickTape: same('选择磁带'),
  play: same('▶ PLAY'),
  close: same('关闭'),
  frame: same('画面'),
  musicPrompt: same('听音乐吗？'),
  yes: same('听'),
  no: same('不了'),
  inProgress: same('录制中'),
  bootLine: same('录音室'),
  tvRole: same('城市声音与影像'),
  fanNote: same('Erol Çelik 同人作品，与 Cartoon Network 无关'),
  about: same('关于我'),
  contact: same('站内导航'),
  cv: same('简历'),
  learned: same('现场手记'),
  role: same('分工'),
  tech: same('标签'),
  date: same('时间'),
  certificates: same('影像'),
  internships: same('现场笔记'),
  certificatesTag: same('影像'),
  internshipsTag: same('现场笔记'),
  moreTapes: same('更多磁带'),
  moreTapesTag: same('磁带盒'),
  relatedTapes: same('相关磁带'),
  todo: same('录制计划'),
} satisfies Record<string, Localized>;

export type UiKey = keyof typeof ui;
