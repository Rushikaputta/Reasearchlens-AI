# Prerequisites: gcloud CLI must be installed and initialized
# Run: gcloud auth login
#      gcloud config set project [YOUR_PROJECT_ID]

$PROJECT_ID = "YOUR_PROJECT_ID"  # Replace with actual project ID
$REGION = "us-central1"
$SERVICE_NAME = "researchlens"
$IMAGE_TAG = "gcr.io/$PROJECT_ID/$SERVICE_NAME"

Write-Host "Building Docker image..."
docker build -t $IMAGE_TAG .

Write-Host "Pushing Docker image to GCR..."
docker push $IMAGE_TAG

Write-Host "Deploying to Cloud Run..."
gcloud run deploy $SERVICE_NAME `
    --image $IMAGE_TAG `
    --platform managed `
    --region $REGION `
    --allow-unauthenticated `
    --port 8080 `
    --memory 2Gi `
    --cpu 2

Write-Host "Deployment completed!"
