# Deploy ShopPulse Analytics for free

## Streamlit Community Cloud (recommended)

1. Sign in at https://share.streamlit.io/ using the GitHub account that owns this repository.
2. Click **Create app** → **Deploy a public app from GitHub** (wording may vary).
3. Repository: `tnikithakl77/end-to-end_E-Commerce-Funnel`
4. Branch: `main`
5. Main file path: `app.py`
6. Click **Deploy** and wait for the build to finish.
7. Streamlit will provide a public URL similar to `https://<app-name>.streamlit.app/`. Copy that exact URL to share; the app may sleep when inactive and wake on visits.

The app generates its data on your local machine in the quick-start instructions. For cloud deployment, commit the generated CSVs to the repository (they are gitignored by default), OR add a one-time data-generation step to the app. For this project, easiest is to generate the synthetic data locally, then remove the `data/*.csv` ignore rule and commit the four generated CSVs. Keep real/private customer data out of a public repository.

## Troubleshooting
- Confirm `app.py` is the entrypoint.
- Dependencies are listed in `requirements.txt`.
- If the cloud app says data files are missing, generate and upload the synthetic CSVs as described above.
- Review Streamlit app logs for package or CSV schema errors.
