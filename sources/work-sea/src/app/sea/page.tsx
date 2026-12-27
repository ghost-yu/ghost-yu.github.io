import type { Metadata } from "next";
import { Frame, Fx, Pic, Reveal, Scene } from "@/components";
import { work, workPath } from "@/lib/work";

export const metadata: Metadata = {
  title: "海边手记",
  description: work.description,
};

export default function Work() {
  return (
    <>
      <div className="wrap">
        <header className="page-head">
          <Fx steady>
            <h1 className="wavy">Work</h1>
          </Fx>
          <p>
            {work.headline} · {work.intro}{" "}
            <a className="tag small" href="/work/projects/" aria-label={work.methods.title}>工作方法</a>
          </p>
        </header>
      </div>
      <Scene page="work" small />
      <div className="wrap">
        <div className="shots">
          {work.projects.map((project, n) => (
            <Reveal key={project.slug}>
              <a href={workPath(project.slug)} className="shot sketch">
                <Frame />
                <Pic name={"grow-" + (n % 4)} width={600} height={80} className="grown" />
                {project.image && (
                  <img
                    className="frame"
                    src={project.image}
                    alt={project.alt}
                    loading="lazy"
                  />
                )}
                <h3>{project.title}</h3>
                <p>{project.summary}</p>
              </a>
            </Reveal>
          ))}
        </div>
      </div>
    </>
  );
}
