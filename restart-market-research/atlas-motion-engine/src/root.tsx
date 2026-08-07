import { Composition } from "remotion";
import { PourMoltenIron } from "./pour-molten-iron";
import { IndustrialAtlas30s } from "./industrial-atlas-30s";

export const Root = () => (
  <>
    <Composition id="PourMoltenIron" component={PourMoltenIron} durationInFrames={76} fps={30} width={1920} height={1080} />
    <Composition id="IndustrialAtlas30s" component={IndustrialAtlas30s} durationInFrames={908} fps={30} width={1920} height={1080} />
  </>
);
