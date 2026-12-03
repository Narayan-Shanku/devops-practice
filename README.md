# DevOps practice: one full cycle

Code → Test → Build (Docker) → CI/CD (GitHub Actions) → Deploy (Kubernetes) → Change → Repeat

## No Docker on your laptop? Use GitHub Codespaces (recommended)
Nothing to install. The `.devcontainer` folder sets up Python, Docker, kubectl and minikube for you.

1. Create a new public GitHub repo named `devops-practice`
2. On the repo page click **Add file > Upload files**, drag in everything from this folder (including the hidden `.github` and `.devcontainer` folders), and commit to `main`
   - Hidden folders not showing? Mac: Cmd+Shift+. in Finder. Windows: View > Show > Hidden items
3. Click **Code > Codespaces > Create codespace on main**
4. Wait 2–3 minutes for setup. You get VS Code in the browser with a terminal
5. Check: `docker --version`, `kubectl version --client`, `minikube version`

Then follow the stages below in that terminal. Use the **minikube** commands in stages 4 and 6.
When a port opens, Codespaces shows a popup. Click **Open in Browser** instead of using localhost.
Stop the codespace when you're done (Code > Codespaces > ... > Stop) to save your free hours.

Uploading through the web page already pushed your code, so in Stage 3 just open the Actions tab and the pipeline will be running.

## Or install locally
- Python 3.12, Git, Docker Desktop
- kubectl and kind (`brew install kubectl kind` on Mac, or `choco install kubernetes-cli kind` on Windows)

---

## Stage 1: Code and test locally
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest -v                       # 3 tests should pass
python app.py                   # open http://localhost:5000
```

## Stage 2: Containerize (Docker)
```bash
docker build -t devops-practice:v1 .
docker run -p 5000:5000 devops-practice:v1
```
Open http://localhost:5000. Same app, now inside a container.

## Stage 3: CI/CD (GitHub Actions)
1. Create a new public GitHub repo named `devops-practice`
2. Push this folder:
```bash
git init
git add .
git commit -m "first pipeline"
git branch -M main
git remote add origin https://github.com/Narayan-shanku/devops-practice.git
git push -u origin main
```
3. Open the repo's **Actions** tab. You'll see two jobs:
   - `test` runs pytest
   - `build-and-push` builds the image and pushes it to GitHub Container Registry
4. Find the image under your GitHub profile > **Packages**

**Break it on purpose:** change `assert ... == 5` to `== 6` in test_app.py, push, and watch the pipeline go red. The image never gets built. That is the whole point of CI. Fix it and push again.

## Stage 4: Deploy (Kubernetes)

**In Codespaces (minikube):**
```bash
minikube start
minikube image load devops-practice:v1
kubectl apply -f k8s/
kubectl get pods                        # 2 pods should reach Running
kubectl port-forward service/devops-practice 8080:80
```

**Locally (kind):**
```bash
kind create cluster --name practice
kind load docker-image devops-practice:v1 --name practice
kubectl apply -f k8s/
kubectl get pods                        # 2 pods should reach Running
kubectl port-forward service/devops-practice 8080:80
```
Open http://localhost:8080

## Stage 5: Operate (see Kubernetes self-heal and scale)
```bash
kubectl delete pod <one-pod-name>       # watch a new one replace it
kubectl get pods -w
kubectl scale deployment devops-practice --replicas=4
kubectl logs deployment/devops-practice
```

## Stage 6: Ship a change (the loop)
1. Change the message in app.py, and set `APP_VERSION` to `v2` in k8s/deployment.yaml
2. `pytest -v`
3. `docker build -t devops-practice:v2 .`
4. `minikube image load devops-practice:v2` (Codespaces) or `kind load docker-image devops-practice:v2 --name practice` (local)
5. Change `image:` in k8s/deployment.yaml to `devops-practice:v2`, then `kubectl apply -f k8s/`
6. `kubectl rollout status deployment/devops-practice` (zero-downtime rolling update)
7. Made a mistake? `kubectl rollout undo deployment/devops-practice`
8. Commit and push so CI runs on the new version too

## Clean up
```bash
minikube delete                         # Codespaces
kind delete cluster --name practice     # local
```

## Level-ups once this works
- Add a `flake8` lint step to the workflow
- Add a Trivy image scan to the pipeline (DevSecOps)
- Install ArgoCD in kind so it deploys from your repo automatically (GitOps)
- Swap the Flask app for a small scikit-learn model behind `/predict` (MLOps)
