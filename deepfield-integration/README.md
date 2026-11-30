# DEEPFIELD V0.8 integration

This branch is isolated from the deployed main branch. No existing portfolio content is replaced.

1. Upload the unchanged DEEPFIELD_V0.8_Web_Candidate.zip to the root of this branch.
2. The DEEPFIELD workflow exports Godot 4.5.1 with the included single-thread Web preset, checks output, and runs a Chromium startup smoke test.
3. On success it commits the generated game under static/deepfield and inserts one game card into templates/home.html, preserving existing content.
4. Review the artifact screenshot and manually test all five modes, browser CSV download, and navigation controls before merging the branch into main.
5. Render should redeploy automatically if the existing service is connected to main with automatic deployment enabled. Verify the homepage and /static/deepfield/index.html after deployment.

The smoke test checks startup, not the full engineering functionality. If export or startup fails, no game card is committed. No Render settings or other tools are changed.
