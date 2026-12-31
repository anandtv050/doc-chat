import { createContext, useContext } from 'react'

/** What a component gets with no MeProvider above it: a signed-out user, never null. */
const SIGNED_OUT = {
  me: null,
  plans: [],
  loading: false,
  suspended: false,
  session: 0,
  setMe: () => {},
  refresh: async () => null,
  signOut: async () => {},
}

export const MeContext = createContext(SIGNED_OUT)

/**
 * The signed-in user and the plans, shared by every page: { me, plans, loading, session, ... }.
 * `me` is null while loading and when signed out; `loading` tells the two apart.
 */
export const useMe = () => useContext(MeContext)
