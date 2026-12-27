import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Frame, Fx, Heading, Reveal, Scene } from "@/components";
import { work, workPath } from "@/lib/work";

export const dynamicParams = false;

export function generateStaticParams() {
  return [{ slug: [] }, ...work.projects.map(({ slug }) => ({ slug: [slug] }))];
}

type Params = { params: Promise<{ slug?: string[] }> };

function findProject(slug?: string[]) {
  if (!slug?.length) return undefined;
  const project = work.projects.find((item) => item.slug === slug[0]);
  if (slug.length !== 1 || !project) notFound();
  return project;
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const project = findProject((await params).slug);
  return {
    title: project?.title ?? work.methods.title,
    description: project?.summary ?? work.methods.intro,
  };
}

const places = ["home", "about", "code", "gallery"] as const;

export default async function Project({ params }: Params) {
  const project = findProject((await params).slug);
  const others = work.projects.filter((item) => item !== project);
  const scene = project ? places[work.projects.indexOf(project) % places.length] : "about";
  return (
    <>
      <div className="narrow">
        <header className="page-head">
          <Fx steady>
            <h1 className="wavy">{project?.title ?? work.methods.title}</h1>
          </Fx>
          <p>{project?.summary ?? work.methods.intro}</p>
          <div className="tags">
            {project && (
              <>
                <time className="tag small" dateTime={project.date}>{project.date}</time>
                {project.role && <span className="tag small">{project.role}</span>}
                <span className="tag small">{project.status === "in-progress" ? "进行中" : "已完成"}</span>
                {project.tags.filter((tag) => tag !== project.role).map((tag) => (
                  <span className="tag small" key={tag}>{tag}</span>
                ))}
              </>
            )}
            <a className="tag" href="/work/sea/">全部项目</a>
          </div>
        </header>
      </div>
      <Scene page={scene} small />
      <article className="narrow">
        {project?.image && (
          <div className="cover sketch">
            <Frame />
            <img src={project.image} alt={project.alt} />
          </div>
        )}

        {/* Sanitized by the site generator before this static export. */}
        <div className="prose" dangerouslySetInnerHTML={{ __html: project?.html ?? work.methods.html }} />
        {project && project.gallery.length > 0 && (
          <div className="prose">
            {project.gallery.map((photo, index) => (
              <p key={photo.image + "-" + index}><img src={photo.image} alt={photo.alt} loading="lazy" /></p>
            ))}
          </div>
        )}

        {others.length > 0 && (
          <Reveal as="section" className="section">
            <Heading line={2}>{project ? "其他项目" : "全部项目"}</Heading>
            <ul className="rows">
              {others.map((item) => (
                <li key={item.slug}>
                  <div className="row-head">
                    <a href={workPath(item.slug)}>{item.title}</a>
                  </div>
                  <p>{item.summary}</p>
                </li>
              ))}
            </ul>
          </Reveal>
        )}
      </article>
    </>
  );
}
