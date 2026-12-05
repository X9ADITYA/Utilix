import {getFirestore,doc,getDoc,setDoc} from 'firebase/firestore'
import {getApps} from 'firebase/app'
export async function readProgress(uid){const snap=await getDoc(doc(getFirestore(getApps()[0]),'learningProgress',uid));if(!snap.exists())return null;const value=snap.data();try{return {...JSON.parse(value.data),modifiedAt:value.updatedAt||0}}catch{return null}}
export async function writeProgress(uid,data){await setDoc(doc(getFirestore(getApps()[0]),'learningProgress',uid),{data:JSON.stringify(data),updatedAt:data.modifiedAt})}
