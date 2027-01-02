// Snapshot once at rest. Offsets are in parent-local units, as exported by device_mesh.
export function assembly(root, layout = group => group.userData) {
  const rows = root.children.map(group => {
    const {layer, explode} = layout(group)
    const rest = group.position.clone()
    const target = offset => {
      if (!Array.isArray(offset) || offset.length !== 3 || !offset.every(Number.isFinite))
        throw Error('Missing layer/explode vector: ' + group.name)
      return rest.clone().add(rest.clone().fromArray(offset))
    }
    return {group, poses:[rest, target(layer), target(explode)]}
  })
  return (segment, progress) => {
    if (![0,1,2].includes(segment) || !(progress >= 0 && progress <= 1) || !Number.isFinite(progress))
      throw Error('Expected segment 0/1/2 and progress 0..1')
    for (const {group,poses} of rows) {
      const next = poses[(segment+1)%3]
      if (progress===1) group.position.copy(next)
      else group.position.lerpVectors(poses[segment],next,progress)
    }
    root.updateMatrixWorld(true)
  }
}
