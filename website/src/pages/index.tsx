import type { ReactNode } from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import HomepageFeatures from '@site/src/components/HomepageFeatures';
import Heading from '@theme/Heading';

import styles from './index.module.css';

function HomepageHeader() {
  const { siteConfig } = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <Heading as="h1" className="hero__title">
          {siteConfig.title}
        </Heading>
        <p className="hero__subtitle">{siteConfig.tagline}</p>
        <div className={styles.buttons}>
          <Link
            className="button button--secondary button--lg"
            to="/docs/">
            Get Started - 5min ⏱️
          </Link>
        </div>
      </div>
    </header>
  );
}

export default function Home(): ReactNode {
  const { siteConfig } = useDocusaurusContext();
  return (
    <Layout
      title={`Hello from ${siteConfig.title}`}
      description="Build Enterprise-Ready AI Agents with Ease">
      <HomepageHeader />
      <main>
        <div className="container padding-vert--xl">
          <div className="row">
            <div className="col col--4">
              <div className="text--center">
                <Heading as="h3">Easy to Use</Heading>
                <p>
                  Vanaras was designed from the ground up to be easily installed and
                  used to get your AI agents up and running quickly.
                </p>
              </div>
            </div>
            <div className="col col--4">
              <div className="text--center">
                <Heading as="h3">Enterprise Ready</Heading>
                <p>
                  Built with security, scalability, and compliance in mind.
                  Ready for production deployment in enterprise environments.
                </p>
              </div>
            </div>
            <div className="col col--4">
              <div className="text--center">
                <Heading as="h3">Open Core</Heading>
                <p>
                  Open source core framework with a powerful plugin architecture
                  for extending functionality.
                </p>
              </div>
            </div>
          </div>
        </div>
      </main>
    </Layout>
  );
}
