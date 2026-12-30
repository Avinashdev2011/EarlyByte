export const SITE = {
  name: 'EarlyByte',
  tagline: 'Early Tech, AI, Security & DevTools News',
  description:
    'Fast, concise coverage of breaking technology, AI releases, developer tools, cybersecurity, and cloud infrastructure.',
  url: 'https://earlybyte.avinashkale2752005.workers.dev',
  twitterHandle: '@earlybyte',
  email: 'contact@earlybyte.avinashkale2752005.workers.dev',
  // Set your Google AdSense publisher ID if used alongside or instead of Adsterra
  adsenseClientId: '',
  // Set your Buttondown / newsletter form action URL when ready
  newsletterActionUrl: '',
  adsterra: {
    enabled: true,
    popunderSrc: 'https://afders.org/1/3c57dd3f280559610230298239310c3d',
    socialBarSrc: 'https://bicea.org/14/648d9a110bcb692aae4f55656eb20871',
    nativeBanner: {
      src: 'https://bicea.org/21/a271dc5944276a15883f6be77938495c',
      containerId: 'container-a271dc5944276a15883f6be77938495c',
    },
    smartlinkUrl: 'https://arwf.org/4/1eb073896596d816146afe217282fa5e',
    banners: {
      '728x90': {
        key: '556d3b39e286faca0febd97f1212accc',
        width: 728,
        height: 90,
        src: 'https://bicea.org/22/556d3b39e286faca0febd97f1212accc',
      },
      '468x60': {
        key: 'd0be580406de3e8784e60da672115dc5',
        width: 468,
        height: 60,
        src: 'https://bicea.org/22/d0be580406de3e8784e60da672115dc5',
      },
      '320x50': {
        key: '1bcfb22201228163c359b8a4e68d3567',
        width: 320,
        height: 50,
        src: 'https://bicea.org/22/1bcfb22201228163c359b8a4e68d3567',
      },
      '300x250': {
        key: '7d0b0cfdfb39ade491643f8f582cd913',
        width: 300,
        height: 250,
        src: 'https://bicea.org/22/7d0b0cfdfb39ade491643f8f582cd913',
      },
      '160x300': {
        key: 'b403251ebd83c892b51b07253c99a821',
        width: 160,
        height: 300,
        src: 'https://bicea.org/22/b403251ebd83c892b51b07253c99a821',
      },
      '160x600': {
        key: '3893a3d7f0d666237491c5ef7b064cc4',
        width: 160,
        height: 600,
        src: 'https://bicea.org/22/3893a3d7f0d666237491c5ef7b064cc4',
      },
    },
  },
};

export const CATEGORIES: Record<string, { label: string; description: string }> = {
  ai: {
    label: 'AI & ML',
    description: 'Model releases, open-weights benchmarks, and AI developer tools.',
  },
  devtools: {
    label: 'DevTools',
    description: 'Frameworks, compilers, SDKs, and developer productivity releases.',
  },
  security: {
    label: 'Security',
    description: 'Vulnerability advisories, patches, and defensive engineering.',
  },
  hardware: {
    label: 'Hardware',
    description: 'Chips, GPUs, edge devices, and compute infrastructure.',
  },
  cloud: {
    label: 'Cloud',
    description: 'Serverless, edge networks, Kubernetes, and platform updates.',
  },
};
