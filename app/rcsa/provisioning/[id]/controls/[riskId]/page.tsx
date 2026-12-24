import { ProvisioningAppliedControlsPage } from '@/components/pages/provisioning-applied-controls'
import { AppLayout } from '@/components/app-layout'

export default async function AppliedControlsPage({ params }: { params: Promise<{ id: string; riskId: string }> }) {
  const { id, riskId } = await params;
  return (
    <AppLayout>
      <ProvisioningAppliedControlsPage assessmentId={id} riskId={riskId} />
    </AppLayout>
  )
}
