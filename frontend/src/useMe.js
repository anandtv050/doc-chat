import { createContext, useContext } from 'react'

/** The signed-in user, shared by every page. `me` is undefined while loading, null when signed out. */
export const MeContext = createContext(null)
export const useMe = () => useContext(MeContext)
