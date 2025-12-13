# Nix Flake Usage

## Building the Flake

The first build will take a long time because it needs to build PyTorch and triton from source. This can take 30+ minutes.

### Speed up builds with binary caches

Add these to your `/etc/nix/nix.conf` or `~/.config/nix/nix.conf`:

```nix
substituters = https://cache.nixos.org https://nix-community.cachix.org
trusted-public-keys = cache.nixos.org-1:6NCHdD59X431o0gWypbMrAURkbJ16ZPMQFG2cQgSf1= nix-community.cachix.org-1:mB9FSh9qf2dCimDSUo8Zy7bkq5CX+/rkCWyvRCYg3Fs=
```

Then run:
```bash
nix run cachix use nix-community
```

### Building

```bash
# Build the package
nix build .

# Run directly (will build if needed)
nix run ./

# Or from GitHub (once pushed)
nix run github:your-username/voice-detection
```

### Alternative: Use devenv or uv

If you want to avoid the long build time, use `devenv` or `uv` which install packages via pip with pre-built wheels:

```bash
# Using devenv
devenv shell
devenv install

# Using uv
uv venv
uv pip install -e .
```

