+++
summary = "Use GitHub Actions to build, test, and publish your site from the template."
meta = "GitHub Actions · Pages"
hero = { theme = "environment" }
+++
# Publish on GitHub Pages

The workflow publishes the contents of `dist/`, not the entire repository. Readers receive static HTML. The web server does not need Python or Node.js.

## Create the repository

In the template repository, select **Use this template → Create a new repository**. In the new repository, open **Settings → Pages**. Under **Build and deployment**, set **Source** to **GitHub Actions**.

## Run the first deployment

Open **Actions**, select the **Pages** workflow, and choose **Run workflow** on the default branch. You can also push a change to that branch to start a deployment.

1. The `build` job installs the locked dependencies, generates the pages, and checks local links.
2. Browser tests check navigation, layout, and interactive controls.
3. The `deploy` job publishes the static files through the `github-pages` environment.

Pull requests run the build and tests without deploying. If a step fails, open its log and [check the error message](checks.md) before pushing a fix.

## Check the project URL

Project sites often live under a path such as `/my-handbook/`. The template uses relative links between the home page, chapters, images, and source previews. You do not need to hardcode the repository name.

Open the URL from the deployment, follow a chapter link, and reload the chapter. If the home page works but the chapter has no styles, look for paths starting with `/` in any HTML you added.
