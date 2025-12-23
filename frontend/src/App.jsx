import React, {useState, useEffect} from 'react'

function Nav({setView}){
  return (
    <nav style={{display:'flex',gap:10,marginBottom:20}}>
      <button onClick={()=>setView('home')}>Home</button>
      <button onClick={()=>setView('contacts')}>Contacts</button>
      <button onClick={()=>setView('products')}>Products</button>
      <button onClick={()=>setView('invoices')}>Invoices</button>
      <button onClick={()=>setView('reports')}>Reports</button>
      <button onClick={()=>setView('admin')}>Admin</button>
    </nav>
  )
}

function Home(){
  return (
    <div>
      <h2>Welcome to Minimal ERP</h2>
      <p>Use the navigation to manage contacts, products, invoices and reports.</p>
    </div>
  )
}

function AdminDashboard(){
  const [sso, setSso] = useState({})
  const [users, setUsers] = useState([])
  const [userForm, setUserForm] = useState({name:'', email:'', is_admin:false})
  const [status, setStatus] = useState('')

  async function loadSso(){
    try{
      const res = await fetch('/admin/sso')
      if(res.ok){ setSso(await res.json()) } else { setSso(null) }
    }catch(e){ setSso(null) }
  }

  async function loadUsers(){
    try{
      const res = await fetch('/admin/users')
      if(res.ok){ setUsers(await res.json()) } else { setUsers([]) }
    }catch(e){ setUsers([]) }
  }

  useEffect(()=>{ loadSso(); loadUsers() }, [])

  async function saveSso(){
    try{
      const res = await fetch('/admin/sso', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(sso)})
      if(res.ok) setStatus('SSO saved')
      else setStatus('Failed to save SSO (check admin auth)')
    }catch(e){ setStatus('Error saving SSO') }
  }

  async function createUser(){
    try{
      const res = await fetch('/admin/users', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(userForm)})
      if(res.ok){ setUserForm({name:'',email:'',is_admin:false}); loadUsers(); setStatus('User created') }
      else { setStatus('Failed to create user (check admin auth)') }
    }catch(e){ setStatus('Error creating user') }
  }

  async function toggleAdmin(u){
    try{
      const res = await fetch(`/admin/users/${u.id}`, {method:'PUT', headers:{'Content-Type':'application/json'}, body: JSON.stringify({is_admin: !u.is_admin})})
      if(res.ok){ loadUsers(); setStatus('User updated') } else setStatus('Failed to update user')
    }catch(e){ setStatus('Error updating user') }
  }

  return (
    <div>
      <h2>Admin Dashboard</h2>
      <div style={{display:'flex',gap:20}}>
        <div style={{flex:1}}>
          <h3>SSO Settings</h3>
          {sso ? (
            <div style={{display:'grid',gridTemplateColumns:'200px 1fr',gap:8,maxWidth:800}}>
              <label>OIDC Discovery URL</label><input value={sso.OAUTH_DISCOVERY_URL||''} onChange={e=>setSso({...sso,OAUTH_DISCOVERY_URL:e.target.value})} />
              <label>Client ID</label><input value={sso.OAUTH_CLIENT_ID||''} onChange={e=>setSso({...sso,OAUTH_CLIENT_ID:e.target.value})} />
              <label>Client Secret</label><input value={sso.OAUTH_CLIENT_SECRET||''} onChange={e=>setSso({...sso,OAUTH_CLIENT_SECRET:e.target.value})} />
              <label>Authorize URL</label><input value={sso.OAUTH_AUTHORIZE_URL||''} onChange={e=>setSso({...sso,OAUTH_AUTHORIZE_URL:e.target.value})} />
              <label>Token URL</label><input value={sso.OAUTH_TOKEN_URL||''} onChange={e=>setSso({...sso,OAUTH_TOKEN_URL:e.target.value})} />
              <label>JWT Secret</label><input value={sso.JWT_SECRET||''} onChange={e=>setSso({...sso,JWT_SECRET:e.target.value})} />
            </div>
          ) : <div>Unable to load SSO settings (requires admin authentication)</div>}
          <div style={{marginTop:8}}>
            <button onClick={saveSso}>Save SSO Settings</button>
            <span style={{marginLeft:10}}>{status}</span>
          </div>
        </div>

        <div style={{width:420}}>
          <h3>Users</h3>
          <div style={{display:'flex',gap:8}}>
            <input placeholder='Name' value={userForm.name} onChange={e=>setUserForm({...userForm,name:e.target.value})} />
            <input placeholder='Email' value={userForm.email} onChange={e=>setUserForm({...userForm,email:e.target.value})} />
            <label style={{display:'flex',alignItems:'center',gap:6}}><input type='checkbox' checked={userForm.is_admin} onChange={e=>setUserForm({...userForm,is_admin:e.target.checked})} /> Admin</label>
            <button onClick={createUser}>Create</button>
          </div>
          <ul style={{marginTop:10}}>
            {users.map(u=> (
              <li key={u.id} style={{marginBottom:6}}>
                {u.name || u.email} — {u.email} — Admin: {u.is_admin ? 'Yes' : 'No'} <button onClick={()=>toggleAdmin(u)} style={{marginLeft:8}}>Toggle Admin</button>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}

function EndUserLanding(){
  return (
    <div>
      <h2>End-User Home</h2>
      <p>Quick actions:</p>
      <ul>
        <li>Point-of-sale: Create quick sales and receipts.</li>
        <li>View invoices and request refunds.</li>
        <li>Check product availability.</li>
      </ul>
    </div>
  )
}

function ContactsPage(){
  const [contacts, setContacts] = useState([])
  const [form, setForm] = useState({name:'', email:'', phone:''})
  async function load(){ const res = await fetch('/crm/contacts'); setContacts(await res.json()) }
  useEffect(()=>{ load() }, [])
  async function create(){ await fetch('/crm/contacts', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(form)}); setForm({name:'',email:'',phone:''}); load() }
  return (
    <div>
      <h2>Contacts</h2>
      <div style={{display:'flex',gap:8,marginBottom:8}}>
        <input placeholder='Name' value={form.name} onChange={e=>setForm({...form,name:e.target.value})} />
        <input placeholder='Email' value={form.email} onChange={e=>setForm({...form,email:e.target.value})} />
        <input placeholder='Phone' value={form.phone} onChange={e=>setForm({...form,phone:e.target.value})} />
        <button onClick={create}>Create</button>
      </div>
      <ul>{contacts.map(c=> <li key={c.id}>{c.name} — {c.email} — {c.phone}</li>)}</ul>
    </div>
  )
}

function ProductsPage(){
  const [products, setProducts] = useState([])
  const [form, setForm] = useState({name:'', sku:'', default_unit_price:0})
  async function load(){ const res = await fetch('/pos/products'); setProducts(await res.json()) }
  useEffect(()=>{ load() }, [])
  async function create(){ await fetch('/pos/products', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(form)}); setForm({name:'',sku:'',default_unit_price:0}); load() }
  return (
    <div>
      <h2>Products</h2>
      <div style={{display:'flex',gap:8,marginBottom:8}}>
        <input placeholder='Name' value={form.name} onChange={e=>setForm({...form,name:e.target.value})} />
        <input placeholder='SKU' value={form.sku} onChange={e=>setForm({...form,sku:e.target.value})} />
        <input placeholder='Price' type='number' value={form.default_unit_price} onChange={e=>setForm({...form,default_unit_price:parseFloat(e.target.value||0)})} />
        <button onClick={create}>Create</button>
      </div>
      <ul>{products.map(p=> <li key={p.id}>{p.name} — ${p.default_unit_price || p.price || 0}</li>)}</ul>
    </div>
  )
}

function InvoicesPage(){
  const [contacts,setContacts]=useState([])
  const [products,setProducts]=useState([])
  const [items,setItems]=useState([])
  const [contactId,setContactId]=useState('')
  const [invoices,setInvoices]=useState([])
  useEffect(()=>{ fetch('/crm/contacts').then(r=>r.json()).then(setContacts); fetch('/pos/products').then(r=>r.json()).then(setProducts); loadInvoices() }, [])
  function addLine(){ setItems([...items,{product_id:'', quantity:1, unit_price:0}]) }
  function updateLine(i,key,value){ const copy = items.slice(); copy[i][key]=value; setItems(copy) }
  async function create(){ const payload={contact_id:parseInt(contactId), items: items.map(it=>({product_id: parseInt(it.product_id), quantity: parseInt(it.quantity), unit_price: parseFloat(it.unit_price)}))}; await fetch('/invoices',{method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)}); setItems([]); setContactId(''); loadInvoices() }
  async function loadInvoices(){ const res = await fetch('/invoices'); setInvoices(await res.json()) }
  return (
    <div>
      <h2>Invoices</h2>
      <div style={{marginBottom:10,display:'flex',gap:8,alignItems:'center'}}>
        <select value={contactId} onChange={e=>setContactId(e.target.value)}>
          <option value=''>Select contact</option>
          {contacts.map(c=> <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <button onClick={addLine}>Add line</button>
        <button onClick={create}>Create Invoice</button>
      </div>
      {items.map((it,i)=> (
        <div key={i} style={{display:'flex',gap:8,marginBottom:6}}>
          <select value={it.product_id} onChange={e=>updateLine(i,'product_id',e.target.value)}>
            <option value=''>Product</option>
            {products.map(p=> <option key={p.id} value={p.id}>{p.name}</option>)}
          </select>
          <input type='number' value={it.quantity} onChange={e=>updateLine(i,'quantity',e.target.value)} style={{width:70}} />
          <input type='number' value={it.unit_price} onChange={e=>updateLine(i,'unit_price',e.target.value)} style={{width:100}} />
        </div>
      ))}
      <h3>Existing Invoices</h3>
      <ul>
        {invoices.map(inv=> (
          <li key={inv.id} style={{marginTop:8}}>
            Invoice #{inv.id} — Contact {inv.contact_id} — Total ${inv.total}
            <ul>{inv.items.map(it=> <li key={it.id}>Product {it.product_id} x{it.qty || it.quantity} — ${it.line_total || it.total}</li>)}</ul>
          </li>
        ))}
      </ul>
    </div>
  )
}

function ReportsPage(){
  const [report,setReport]=useState(null)
  async function load(){ const res = await fetch('/reports/sales'); setReport(await res.json()) }
  useEffect(()=>{ load() }, [])
  return (
    <div>
      <h2>Reports</h2>
      <button onClick={load}>Load Sales</button>
      {report && <div>Total sales: ${report.total_sales}</div>}
    </div>
  )
}

export default function App(){
  const [view,setView] = useState('home')
  const [user,setUser] = useState(null)

  async function loadUser(){
    try{
      const res = await fetch('/auth/me')
      if(res.ok){
        setUser(await res.json())
      } else setUser(null)
    } catch(e){ setUser(null) }
  }

  useEffect(()=>{ loadUser() }, [])

  return (
    <div style={{padding:20,fontFamily:'Arial'}}>
      <h1>Minimal ERP</h1>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
        <Nav setView={setView} />
        <div>
          {user ? (
            <>
              <span style={{marginRight:10}}>Hello, {user.name || user.email}</span>
              <button onClick={()=> window.location.href='/auth/logout'}>Logout</button>
            </>
          ) : (
            <button onClick={()=> window.location.href='/auth/login'}>Login with SSO</button>
          )}
        </div>
      </div>

      {view==='home' && <Home />}
      {view==='contacts' && <ContactsPage />}
      {view==='products' && <ProductsPage />}
      {view==='invoices' && <InvoicesPage />}
      {view==='reports' && <ReportsPage />}
      {view==='admin' && <AdminDashboard />}
      {view==='enduser' && <EndUserLanding />}
    </div>
  )
}
