# SPDX-License-Identifier: MIT
{ lib }:
{
  producer,
  system,
  lockedPackages,
  targets,
  runCommand,
  python3,
}:
let
  validTarget =
    target:
    builtins.isAttrs target
    &&
      removeAttrs target [
        "owner"
        "library"
        "headers"
      ] == { }
    && builtins.isString (target.owner or null)
    && builtins.hasAttr target.owner lockedPackages
    && builtins.isString (target.library or null)
    && builtins.isAttrs (target.headers or { })
    && lib.all (name: builtins.isString name && builtins.hasAttr name lockedPackages) (
      builtins.attrValues (target.headers or { })
    );
  owners = lib.concatMap (target: [ target.owner ] ++ builtins.attrValues (target.headers or { })) (
    builtins.attrValues targets
  );
  selectedPackages = lib.getAttrs (lib.unique owners) lockedPackages;
  verified =
    runCommand "conda-native-ownership"
      {
        nativeBuildInputs = [ python3 ];
        spec = builtins.toJSON {
          inherit targets;
          producer = toString producer;
          packages = selectedPackages;
        };
        passAsFile = [ "spec" ];
      }
      ''
        mkdir -p "$out"
        python -B ${../../tools}/conda_native.py "$specPath" "$out/ownership.json"
      '';
in
assert
  builtins.isAttrs targets && targets != { } && lib.all validTarget (builtins.attrValues targets)
  || throw "purifier: conda native targets require a locked owner, shared library path, and optional header paths";
import ./native-projections.nix { inherit lib; } {
  inherit
    producer
    system
    runCommand
    python3
    ;
  libraries = lib.mapAttrs (_: target: target.library) targets;
  includeDirectories = lib.unique (
    lib.concatMap (target: map dirOf (builtins.attrNames (target.headers or { }))) (
      builtins.attrValues targets
    )
  );
  targetMetadata = lib.mapAttrs (_: target: {
    inherit (target) owner;
    headers = target.headers or { };
    ownershipReceipt = "${verified}/ownership.json";
  }) targets;
}
