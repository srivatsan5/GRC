import { ProvisioningAssessmentDetailsPage } from '@/components/pages/provisioning-assessment-details'
import { AppLayout } from '@/components/app-layout'

export default async function AssessmentDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return (
    <AppLayout>
      <ProvisioningAssessmentDetailsPage assessmentId={id} />
    </AppLayout>
  )
}
