def get_release(self):

    # we have to contain imports and function definitions inside the method,
    # since only `get_release` will be supplied to the manifest file

    import os
    import configparser
    from http.client import HTTPException
    from urllib.request import urlopen

    HERE = self.DATA_PLUGIN_FOLDER

    OWNER = "multiomicsKP"
    REPO = "clinical_trials_kp"
    BRANCH = "main"
    VERSION_FILE = "version.txt"

    # having a hardcoded fallback, although we should always try to infer from git if possible
    FALLBACK_URL = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/refs/heads/{BRANCH}/{VERSION_FILE}"

    def get_version_url(branch="main", logger=None):
        """
        get remote url for version.txt file in the repo, based on the current git config
        """
        config = configparser.ConfigParser(interpolation=None)
        config.read(os.path.join(HERE, ".git", "config"))

        remote = None
        try:
            remote = config.get(
                'remote "origin"', "url",
            )
        except (configparser.NoSectionError, configparser.NoOptionError):
            pass

        # if for any reason we cannot get the remote url, fallback to the hardcoded url
        if not remote:
            if logger:
                logger.warning("Could not get remote url, falling back to hardcoded url")
            return FALLBACK_URL

        remote = remote.rstrip("/").removesuffix(".git")
        remote = remote.replace("git@github.com:", "https://github.com/", 1)
        remote = remote.replace("ssh://git@github.com/", "https://github.com/", 1)
        raw = remote.replace(
            "https://github.com/", "https://raw.githubusercontent.com/", 1
        )

        return f"{raw}/refs/heads/{branch}/{VERSION_FILE}"

    def get_local_version():
        """
        Final fallback to read the version from the local version.txt file
        """
        path = os.path.join(HERE, VERSION_FILE)
        with open(path) as f:
            return f.read().strip()

    version_url = get_version_url(branch=BRANCH, logger=self.logger)
    version = None

    try:
        with urlopen(version_url, timeout=20) as response:
                if 200 <= response.status < 300:
                    version = response.read().decode("utf-8").strip()
    except (OSError, HTTPException, UnicodeDecodeError):
        pass

    if not version:
        self.logger.warning(
            f"Could not retrieve version from {version_url}, falling back to local version.txt"
        )
        version = get_local_version()

    return version
