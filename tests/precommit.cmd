@echo off
setlocal
pushd "%~dp0.." || exit /b 1
git diff --cached --check || goto fail
git diff --cached --quiet
if errorlevel 2 goto fail
if not errorlevel 1 (
    echo No staged changes. Stage the intended files first.
    goto fail
)
git diff --cached --quiet --diff-filter=ACMRT -- results/ build/ ":(icase,glob)**/.env" ":(icase,glob)**/.env.*" ":(icase,glob)**/*.pem" ":(icase,glob)**/*.key" ":(icase,glob)**/*.pfx" ":(icase,glob)**/*.log" ":(icase,glob)**/*.pyc"
if errorlevel 2 goto fail
if errorlevel 1 (
    echo Generated or sensitive paths staged. Review the index before committing.
    goto fail
)
git diff --cached --stat
echo Index checks passed. Review git diff --cached and the RULES.md checklist.
popd
exit /b 0
:fail
popd
exit /b 1
