# Quick Start - Skip Slow Nix Build

The Nix flake builds PyTorch from source which takes 30+ minutes. **Use devenv instead** - it's much faster!

## Fast Setup (Recommended)

```bash
# Enter devenv shell (handles all dependencies)
devenv shell

# Install Python packages (uses pip with pre-built wheels - fast!)
devenv install

# Run the app
devenv run
```

That's it! This takes ~2-3 minutes instead of 30+ minutes.

## Why devenv is faster

- Uses `pip` which downloads pre-built wheels
- Nix builds everything from source (slow for PyTorch)
- devenv already configured in `devenv.nix`

## Using the Nix flake (slow, but reproducible)

If you really want to use the Nix flake:

1. **Cancel the current build** (Ctrl+C)
2. **Set up binary caches** first:
   ```bash
   # Add to ~/.config/nix/nix.conf:
   substituters = https://cache.nixos.org https://nix-community.cachix.org
   trusted-public-keys = cache.nixos.org-1:6NCHdD59X431o0gWypbMrAURkbJ16ZPMQFG2cQgSf1= nix-community.cachix.org-1:mB9FSh9qf2dCimDSUo8Zy7bkq5CX+/rkCWyvRCYg3Fs=
   ```
3. Then build: `nix build .`

But honestly, just use `devenv` - it's the same result, much faster! 🚀

