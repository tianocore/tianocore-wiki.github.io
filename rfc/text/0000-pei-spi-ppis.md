# RFC: PEI SPI Host Controller, Configuration, I/O, and NOR Flash PPIs

## Metadata

- **RFC Number**: TBD
- **Title**: PEI SPI Host Controller, Configuration, I/O, and NOR Flash PPIs
- **Status**: Draft

## Change Log

- 2026-12-24: Initial RFC created

## Motivation

The PI Specification defines SPI host controller, configuration, I/O, and NOR flash access only as DXE and
MM interfaces: EFI_SPI_HC_PROTOCOL, EFI_SPI_CONFIGURATION_PROTOCOL, EFI_SPI_IO_PROTOCOL, and
EFI_SPI_NOR_FLASH_PROTOCOL. edk2 implements them in MdeModulePkg/Bus/Spi as DXE and SMM drivers.

PEI code also needs SPI NOR flash. Typical cases are reading or updating board data, variables, or a firmware
volume before DXE starts. Today a platform does this by calling silicon-specific SPI code from its PEIMs.
That code is duplicated per silicon, cannot reuse the edk2 SPI bus and JEDEC SFDP drivers, and gives other
PEIMs no standard interface to program against.

This RFC proposes four PPIs that mirror the existing protocols, and PEI versions of the edk2 SPI host
controller, SPI bus, and JEDEC SFDP NOR flash drivers that use them.

## Technology Background

- PI Specification 1.6 added EFI_SPI_NOR_FLASH_PROTOCOL. PI Specification 1.8 A defines the full SPI stack:
  host controller, configuration, I/O, and NOR flash protocols, plus the EFI_SPI_BUS and EFI_SPI_PERIPHERAL
  structures that describe the buses and parts on a board.
- edk2 implements that stack in MdeModulePkg/Bus/Spi:
  - SpiHc: produces EFI_SPI_HC_PROTOCOL. Silicon access goes through the SpiHcPlatformLib library class.
  - SpiBus: reads EFI_SPI_CONFIGURATION_PROTOCOL and installs one EFI_SPI_IO_PROTOCOL per peripheral, under
    the peripheral's SpiPeripheralDriverGuid.
  - SpiNorFlashJedecSfdp: binds to EFI_SPI_IO_PROTOCOL under its driver GUID, reads the JEDEC SFDP tables,
    and produces EFI_SPI_NOR_FLASH_PROTOCOL.
- The core logic of these drivers (SpiHc.c, SpiBus.c, SpiNorFlash.c, SpiNorFlashJedecSfdp.c) is
  phase-neutral. Only the files that install the interfaces are DXE or SMM specific.

## Goals

1. Give PEI a standard SPI interface stack with the same layers as DXE: board configuration, host controller,
   bus, and peripheral driver.
2. Reuse the existing edk2 SPI host controller, bus, and JEDEC SFDP code in PEI without copying it.
3. Let a platform describe its SPI buses and peripherals with the same structures in PEI and DXE.
4. Standardize the PPIs in PI Specification Version 1.11 through the Code First process.

## Requirements

1. No change to any existing protocol, GUID, structure, or library class API.
2. Each PPI has the same member layout as the protocol it mirrors.
3. Platforms that do not use the new modules are not affected.
4. The silicon-specific part stays behind the existing SpiHcPlatformLib library class.
5. New interfaces and modules follow the edk2 Code First rules, including the `[CODE_FIRST] 13226` source tags.

## UEFI/PI Specification Impact

The change extends the PI Specification in a compatible way. It adds four PPIs and changes nothing that
already exists. The target is PI Specification Version 1.11, the next PI release.

| PPI | Same structure as | GUID |
| --- | --- | --- |
| EFI_PEI_SPI_HC_PPI | EFI_SPI_HC_PROTOCOL | gEfiPeiSpiHcPpiGuid (new) |
| EFI_PEI_SPI_CONFIGURATION_PPI | EFI_SPI_CONFIGURATION_PROTOCOL | gEfiPeiSpiConfigurationPpiGuid (new) |
| EFI_PEI_SPI_IO_PPI | EFI_SPI_IO_PROTOCOL | none: installed under each peripheral's SpiPeripheralDriverGuid |
| EFI_PEI_SPI_NOR_FLASH_PPI | EFI_SPI_NOR_FLASH_PROTOCOL | gEfiPeiSpiNorFlashPpiGuid (new) |

The specification text and the edk2 headers both define each PPI as a typedef of the matching protocol type.

- Code First issue: <https://github.com/tianocore/edk2/issues/13226>
- Code First pull request: <https://github.com/tianocore/edk2/pull/13227>
- Specification draft: `CodeFirst/PI-SpiPeiPpis.md` on branch `GI13226-spi-pei-ppis`

## Backward Compatibility

- Breaking changes: none. The change only adds headers, GUIDs, and modules.
- Migration path: none required. A platform opts in by adding the new PEIMs and a SpiHcPlatformLib instance
  that works in PEI.
- Deprecation: none.
- Compatibility layer: none needed.

One existing file changes behavior-neutrally: BaseSpiHcPlatformLibNull.inf no longer lists the DXE-only
UefiLib and the unused DevicePathLib, so the NULL instance can also link into a PEIM.

## Platform/Package Impact

- MdePkg
  - New headers: Include/Ppi/SpiHc.h, SpiConfiguration.h, SpiIo.h, SpiNorFlash.h.
  - New GUIDs in MdePkg.dec: gEfiPeiSpiHcPpiGuid, gEfiPeiSpiConfigurationPpiGuid, gEfiPeiSpiNorFlashPpiGuid.
  - Include/Protocol/SpiConfiguration.h now includes Protocol/DevicePath.h so it compiles on its own in PEI.
- MdeModulePkg
  - New PEIMs: Bus/Spi/SpiHc/SpiHcPei.inf, Bus/Spi/SpiBus/SpiBusPei.inf,
    Bus/Spi/SpiNorFlashJedecSfdp/SpiNorFlashJedecSfdpPei.inf. All three are added to MdeModulePkg.dsc.
  - New GUID in MdeModulePkg.dec: gEdk2JedecSfdpSpiPeiDriverGuid, an edk2 implementation GUID like the
    existing gEdk2JedecSfdpSpiDxeDriverGuid and gEdk2JedecSfdpSpiSmmDriverGuid.
  - SpiNorFlashJedecSfdp.c no longer includes UefiBootServicesTableLib.h, so it builds for PEI.
  - BaseSpiHcPlatformLibNull.inf: library class list trimmed as described above.
- Platforms: a platform that wants PEI SPI access provides a SpiHcPlatformLib instance that works in PEI and
  a PEIM that installs EFI_PEI_SPI_CONFIGURATION_PPI. The first user is AMD's AmdPlatformPkg in
  edk2-platforms (<https://github.com/tianocore/edk2-platforms/pull/1060>, draft).

## Unresolved Questions

- None

## Prior Art/Related Work

- edk2 already shares phase-neutral code between PEI, DXE, and MM drivers through thin per-phase entry files.
  The SPI DXE and SMM drivers use this pattern today. This RFC adds a PEI entry file next to them.
- edk2 headers already alias interface types with typedef, for example
  `typedef EFI_MM_CPU_IO_PROTOCOL EFI_SMM_CPU_IO2_PROTOCOL;` and
  `typedef EFI_FIRMWARE_VOLUME_BLOCK_PROTOCOL EFI_FIRMWARE_VOLUME_BLOCK2_PROTOCOL;`.

## Alternatives

### Alternative 1: Platform-specific PEI SPI code with no standard interface

- **Pros**: No specification change. No new edk2 modules.
- **Cons**: Each silicon vendor writes and maintains its own PEI SPI and NOR flash code. PEIMs cannot use a
  common interface, and board SPI descriptions differ between PEI and DXE.
- **Why not chosen**: It keeps the duplication this RFC removes.

### Alternative 2: Define new PEI-specific interfaces with a different layout

- **Pros**: The interfaces could be tuned for PEI, for example for use before permanent memory.
- **Cons**: The existing drivers could not be reused, and platforms would need a second description of their
  SPI buses.
- **Why not chosen**: The existing protocol layouts already work in PEI after memory is installed, and reuse
  is the main goal.

### Alternative 3: Standalone PPI structures instead of typedef aliases

- **Pros**: Each PPI is self-contained in the specification and can change independently later.
- **Cons**: The shared driver code needs casts or wrapper functions between PPI and protocol types, or a
  second copy.
- **Why not chosen**: The layouts are identical, so an alias states that precisely.

## Implementation Design

### Architecture Overview

```mermaid
flowchart TD
    Board["Board PEIM"] -->|installs| Cfg["EFI_PEI_SPI_CONFIGURATION_PPI"]
    Lib["SpiHcPlatformLib (platform)"] --> Hc["SpiHcPei"]
    Hc -->|installs| HcPpi["EFI_PEI_SPI_HC_PPI"]
    Cfg --> Bus["SpiBusPei"]
    HcPpi --> Bus
    Lib -->|GetSpiHcDevicePath| Bus
    Bus -->|"installs one per peripheral, under SpiPeripheralDriverGuid"| Io["EFI_PEI_SPI_IO_PPI"]
    Io --> Nor["SpiNorFlashJedecSfdpPei"]
    Nor -->|installs| NorPpi["EFI_PEI_SPI_NOR_FLASH_PPI"]
    NorPpi --> User["Consumer PEIMs"]
```

### Detailed Design

PPI headers (MdePkg/Include/Ppi) define each PPI as a typedef of the matching protocol, for example:

```c
#define EFI_PEI_SPI_HC_PPI_GUID \
  { 0x8f8f8b8e, 0x6c2a, 0x4d3e, { 0x9a, 0x11, 0x2b, 0x7c, 0x5d, 0x0e, 0x84, 0x21 }}

typedef EFI_SPI_HC_PROTOCOL EFI_PEI_SPI_HC_PPI;

extern EFI_GUID  gEfiPeiSpiHcPpiGuid;
```

SpiHcPei (dependency: gEfiPeiMemoryDiscoveredPpiGuid)

1. Calls GetPlatformSpiHcDetails() to fill Attributes, FrameSizeSupportMask, and MaximumTransferBytes.
   It fails with EFI_DEVICE_ERROR if FrameSizeSupportMask or MaximumTransferBytes is zero.
2. Points ChipSelect, Clock, and Transaction at the shared SpiHc.c functions, which call the
   PlatformSpiHc* functions in SpiHcPlatformLib.
3. Installs EFI_PEI_SPI_HC_PPI. The PPI and its descriptor are one heap allocation.

SpiBusPei (dependency: gEfiPeiSpiConfigurationPpiGuid AND gEfiPeiSpiHcPpiGuid AND
gEfiPeiMemoryDiscoveredPpiGuid)

1. Locates EFI_PEI_SPI_HC_PPI and EFI_PEI_SPI_CONFIGURATION_PPI.
2. Calls GetSpiHcDevicePath() and selects every bus in Buslist whose ControllerPath matches.
3. For each peripheral on those buses, installs EFI_PEI_SPI_IO_PPI under SpiPeripheralDriverGuid. The
   instance copies FrameSizeSupportMask and MaximumTransferBytes from the host controller, maps the HC_*
   attribute bits to SPI_IO_* bits, sets LegacySpiProtocol to NULL, and uses the shared SpiBus.c
   Transaction and UpdateSpiPeripheral functions.
4. Returns the first error it hit, EFI_NOT_FOUND if no bus matched, or EFI_SUCCESS.

SpiNorFlashJedecSfdpPei (dependency: gEdk2JedecSfdpSpiPeiDriverGuid AND gEfiPeiMemoryDiscoveredPpiGuid)

1. Registers a PPI notification on gEdk2JedecSfdpSpiPeiDriverGuid. PEI calls it for instances that are
   already installed and for instances installed later.
2. For each EFI_PEI_SPI_IO_PPI, reads the SFDP tables with the shared SFDP code and installs one
   EFI_PEI_SPI_NOR_FLASH_PPI.

### Code Examples

A board PEIM describes its SPI flash and installs the configuration PPI. The structures are the same ones a
DXE configuration driver uses; only SpiPeripheralDriverGuid names the PEI driver.

```c
STATIC CONST EFI_SPI_PERIPHERAL  mBootFlash = {
  .NextSpiPeripheral       = NULL,
  .FriendlyName            = L"Boot SPI NOR",
  .SpiPeripheralDriverGuid = &gEdk2JedecSfdpSpiPeiDriverGuid,
  .SpiPart                 = &mBootFlashPart,
  .MaxClockHz              = 0,
  .ClockPolarity           = FALSE,
  .ClockPhase              = FALSE,
  .Attributes              = 0,
  .ConfigurationData       = NULL,
  .SpiBus                  = &mSpiBus0,
  .ChipSelect              = NULL,
  .ChipSelectParameter     = NULL
};

STATIC EFI_PEI_PPI_DESCRIPTOR  mSpiConfigPpiList = {
  EFI_PEI_PPI_DESCRIPTOR_PPI | EFI_PEI_PPI_DESCRIPTOR_TERMINATE_LIST,
  &gEfiPeiSpiConfigurationPpiGuid,
  (VOID *)&mSpiConfiguration
};

Status = PeiServicesInstallPpi (&mSpiConfigPpiList);
```

A consumer PEIM reads from SPI NOR flash:

```c
EFI_PEI_SPI_NOR_FLASH_PPI  *SpiNor;

Status = PeiServicesLocatePpi (&gEfiPeiSpiNorFlashPpiGuid, 0, NULL, (VOID **)&SpiNor);
if (!EFI_ERROR (Status)) {
  Status = SpiNor->ReadData (SpiNor, FlashAddress, sizeof (Buffer), Buffer);
}
```

Platform DSC and FDF additions:

```text
[LibraryClasses.common.PEIM]
  SpiHcPlatformLib|<Platform>/Library/SpiHcPlatformLib/SpiHcPlatformLibPei.inf

[Components]  # and the matching FV in the FDF
  MdeModulePkg/Bus/Spi/SpiHc/SpiHcPei.inf
  MdeModulePkg/Bus/Spi/SpiBus/SpiBusPei.inf
  MdeModulePkg/Bus/Spi/SpiNorFlashJedecSfdp/SpiNorFlashJedecSfdpPei.inf
```

## Testing Strategy

- Build: the three PEIMs are in MdeModulePkg.dsc and are built by edk2 CI for every supported architecture
  and toolchain. CI also runs the Uncrustify, ECC, spelling, GUID, and dependency checks on the new code.
- Platform validation: AmdPlatformPkg in edk2-platforms (pull request 1060) integrates the PEIMs with a
  silicon SpiHcPlatformLib and a board configuration PEIM.
- Unit tests: the new PEI entry files are thin. Host-based unit tests that mock PeiServicesLib and
  SpiHcPlatformLib are a possible follow-up, covering configuration matching, error propagation, and PPI
  installation.

## Migration/Adoption Plan

1. **Phase 1**: Merge the MdePkg headers and MdeModulePkg PEIMs through the Code First pull request, with
   `[CODE_FIRST] 13226` tags, after the PI Working Group accepts the specification change.
2. **Phase 2**: Platforms opt in by adding a PEI SpiHcPlatformLib, a board configuration PEIM, and the three
   PEIMs. AmdPlatformPkg is the first.
3. **Phase 3**: Not applicable. Nothing is deprecated.
4. **Phase 4**: The PEI entry files are maintained with the existing MdeModulePkg/Bus/Spi drivers by the
   same maintainers. After PI Specification Version 1.11 is published, the Code First tags are handled as
   agreed in review.

Dependencies and risks:

- The merge depends on the PI Working Group accepting the ECR for PI Specification Version 1.11. If the
  Working Group changes the interface, the headers and PEIMs change to match before merge.
- The PEIMs need permanent memory. Platforms that need SPI NOR before memory is installed are not served by
  this RFC.

## Guide-Level Explanation

### For Package Developers

- Use EFI_PEI_SPI_NOR_FLASH_PPI to read, write, or erase SPI NOR flash in PEI after memory is installed.
  Locate it with PeiServicesLocatePpi() or PeiServicesNotifyPpi(). If a board has more than one flash device,
  use the instance number and check SpiPeripheral.
- A new SPI peripheral driver PEIM registers a notification on its own driver GUID, which the board uses as
  SpiPeripheralDriverGuid, and receives one EFI_PEI_SPI_IO_PPI per peripheral.
- Code that is shared with DXE can take the protocol types, because each PPI is a typedef of its protocol.

### For Platform Developers

- Provide a SpiHcPlatformLib instance that works in PEI. GetSpiHcDevicePath() must return the device path that
  the board configuration uses as ControllerPath.
- Install EFI_PEI_SPI_CONFIGURATION_PPI from a board PEIM. Set SpiPeripheralDriverGuid to
  gEdk2JedecSfdpSpiPeiDriverGuid for flash parts handled by the reference SFDP PEIM.
- Add SpiHcPei, SpiBusPei, and SpiNorFlashJedecSfdpPei to the DSC and to a PEI firmware volume.
- Allocate the configuration data so that it remains valid for as long as the PPIs are used.

### For End Users (if applicable)

No visible change. Firmware can use SPI flash earlier in boot.
