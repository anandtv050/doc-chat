import { allowance } from '../plans.js'
import { useMe } from '../useMe.js'

/** The line under the tools and the drop box. */
export default function FineLine() {
  const free = useMe().plans.find((plan) => plan.id === 'free')
  return (
    <p className="fine">
      {free && `${allowance(free)} free · `}private to your account · never used for training
    </p>
  )
}
