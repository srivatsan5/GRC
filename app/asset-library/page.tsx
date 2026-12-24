'use client'

import { AppLayout } from '@/components/app-layout'
import { AssetLibraryPage } from '@/components/pages/asset-library'

export default function AssetLibraryPageWrapper() {
  return (
    <AppLayout>
      <AssetLibraryPage />
    </AppLayout>
  )
}
