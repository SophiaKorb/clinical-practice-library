# Deployment architecture

## Production model

**Source repository:** Public GitHub repository: `SophiaKorb/clinical-practice-library`.

**Public website:** The static Clinical Practice Library website is hosted on Vercel. The repository itself is public too, so committed source files are publicly readable. Keep private working files and administrative material out of both public surfaces.

Only vetted public-facing resources, metadata, source links, clinical cautions, and author-created shareable materials belong in the repository or website. Clinical, editorial, rights, and publication review remain required before material is approved for public release.

### Vercel

The current site is static and requires no build command. Verify the Vercel project’s production branch and deployment settings before changing hosting or publishing behavior. A branch or draft pull request does not update the production deployment. Verify whether preview deployments are enabled and access-controlled before adding unapproved or sensitive materials.

### GitHub Pages alternative

GitHub Pages is not the current production host. If hosting changes, verify the repository’s current Pages configuration and review the public output before enabling publication.

## Publication boundary

Never publish PHI, completed assessment protocols, restricted test content, proprietary scoring materials, or copyrighted full-text research PDFs unless redistribution is explicitly permitted.
