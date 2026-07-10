import {defineCliConfig} from 'sanity/cli'

export default defineCliConfig({
  api: {
    projectId: 'k6z25cy5',
    dataset: 'production',
  },
  studioHost: 'majed-blog2',
  deployment: {
    appId: 'yimnarzd0zm7kzg2uo6qi6re',
    autoUpdates: true,
  },
})
