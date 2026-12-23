-- Call in the same Studio Play client as the loaded deterministic frame function.
-- Adapt ONLY these bindings to the current production and the precise range being measured.
local scene = workspace:FindFirstChild("FourStepsPreview")
local pose = _G.stepsFrame
local first, last = 0, nil -- set last to the duration in seconds
local function floorY(t) return 0 end -- set per shot, including elevated platforms
-- End bindings
assert(scene and pose and last and last>first, "Bind scene, frame function, interval and floor")
local camera=workspace.CurrentCamera
local rigs,heads={},{}
local links={RootJoint={"HumanoidRootPart","Torso"}, Neck={"Torso","Head"},
 ["Right Hip"]={"Torso","Right Leg"}, ["Left Hip"]={"Torso","Left Leg"},
 ["Right Shoulder"]={"Torso","Right Arm"}, ["Left Shoulder"]={"Torso","Left Arm"}}
for _,hum in scene:GetDescendants() do
 if hum:IsA("Humanoid") then
  local m=hum.Parent
  assert(hum.RigType==Enum.HumanoidRigType.R6,m.Name.." is not R6")
  for k,pair in links do
   local j=m:FindFirstChild(k,true)
   assert(j and j:IsA("Motor6D") and j.Enabled and j.Part0 and j.Part1 and j.Part0==m:FindFirstChild(pair[1]) and j.Part1==m:FindFirstChild(pair[2]),m.Name.." invalid "..k)
  end
  table.insert(rigs,m.Name)
  table.insert(heads,m.Head)
 end
end
assert(#rigs>0,"No R6 rig found")
local result={cast=rigs,first=first,last=last,source="Studio.PlayClient",samples=0,wideLens=0,high=0,far=0,baseDistance=0,basePitch=0,close=0,multi=0,empty=0}
local rs=game:GetService("RunService")
for i=0,math.ceil((last-first)*4)-1 do
 local t=first+i*.25
 pose(t)
 local cf=camera.CFrame
 local height=cf.Position.Y-floorY(t)
 local depth=(cf.Position-camera.Focus.Position).Magnitude
 local pitch=math.deg(math.asin(math.clamp(-cf.LookVector.Y,-1,1)))
 local fov=camera.FieldOfView
 rs.RenderStepped:Wait()
 rs.RenderStepped:Wait()
 local people,biggest=0,0
 local tangent=math.tan(math.rad(fov)/2)
 for _,head in heads do
  local v=cf:PointToObjectSpace(head.Position)
  local span=-2*v.Z*tangent
  if span>0 and head.Transparency<1 and head.LocalTransparencyModifier<1 and math.abs(v.Y)<span/2 and math.abs(v.X)<span*9/32 then
   people+=1
   biggest=math.max(biggest,head.Size.Y/span)
  end
 end
 result.samples+=1
 if fov>=55 and fov<=70 then result.wideLens+=1 end
 if height>=7 and height<=13 then result.high+=1 end
 if depth>=9 then result.far+=1 end
 if depth>=9 and depth<=16 then result.baseDistance+=1 end
 if pitch>=15 and pitch<=30 then result.basePitch+=1 end
 if biggest>=.18 then result.close+=1 end
 if people>=2 then result.multi+=1 elseif people==0 then result.empty+=1 end
end
pose(first)
return game:GetService("HttpService"):JSONEncode(result)
