import data from "../../work-data.json";

type Project = {
  slug: string;
  title: string;
  shortTitle: string;
  role: string;
  date: string;
  summary: string;
  tags: string[];
  status: "done" | "in-progress";
  html: string;
  image: string;
  alt: string;
  gallery: { image: string; alt: string }[];
};

// Only server pages import this build input. The site generator validates the
// content and sanitizes HTML before writing it. No user data is executed as MDX.
export const work = data as {
  name: string;
  headline: string;
  intro: string;
  description: string;
  methods: { title: string; intro: string; html: string };
  projects: Project[];
};

export const workPath = (slug: string) => "/work/projects/" + encodeURIComponent(slug) + "/";
